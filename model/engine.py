"""
Attractor machinery shared by the src/ scripts.

Contains NO biology and NO update rules - those live only in model/rules.py.
This file is pure graph/state-space computation over a supplied next-state map.

Everything here is exact and exhaustive over the 8192-state internal space.
Nothing is sampled except where a function says "stochastic" in its name.
"""

import numpy as np

from . import rules as R


# --------------------------------------------------------------------------
# Synchronous attractors
# --------------------------------------------------------------------------

def sync_attractors(next_state):
    """All synchronous attractors, exactly.

    The synchronous map is a function, so every trajectory enters a cycle after
    a tail of at most N_STATES steps. Composing the map with itself 13 times
    gives f^8192, whose image is exactly the set of states lying on cycles.

    Returns (attractors, basin_sizes) where attractors is a list of lists of
    state ints in cycle order.
    """
    g = next_state.copy()
    for _ in range(R.N_INTERNAL):          # 2^13 = 8192 compositions
        g = g[g]
    cyclic = np.unique(g)

    seen = set()
    attractors = []
    for s0 in cyclic.tolist():
        if s0 in seen:
            continue
        cycle = [s0]
        seen.add(s0)
        s = int(next_state[s0])
        while s != s0:
            cycle.append(s)
            seen.add(s)
            s = int(next_state[s])
        attractors.append(cycle)

    # basin sizes: which cycle each state eventually lands in
    landing = g                                   # state -> some state on its cycle
    cycle_of = {}
    for aid, cyc in enumerate(attractors):
        for s in cyc:
            cycle_of[s] = aid
    basins = np.zeros(len(attractors), dtype=np.int64)
    for aid in np.array([cycle_of[int(s)] for s in landing]):
        basins[aid] += 1
    return attractors, basins


# --------------------------------------------------------------------------
# Asynchronous attractors (terminal SCCs of the async state transition graph)
# --------------------------------------------------------------------------

def _backward_closure(change_mask, seed_mask):
    """States that can reach any state in seed_mask, by vectorised backward
    fixpoint iteration over the asynchronous transition graph.

    Async edge s -> s^(1<<i) exists iff bit i of change_mask[s] is set.
    """
    reach = seed_mask.copy()
    states = R.ALL_STATES
    while True:
        acc = np.zeros(R.N_STATES, dtype=bool)
        for i in range(R.N_INTERNAL):
            has_edge = ((change_mask >> i) & 1).astype(bool)
            acc |= has_edge & reach[states ^ (1 << i)]
        new = reach | acc
        if new.sum() == reach.sum():
            return reach
        reach = new


def async_attractors(change_mask):
    """All asynchronous attractors, exactly, as terminal SCCs.

    Fast path: fixed points are the states with no outgoing edge. If every
    state can reach some fixed point then no cyclic terminal SCC can exist
    (a state inside one could never leave it, so could never reach a fixed
    point), and the attractor set is exactly the fixed points.

    Slow path: any cyclic terminal SCC lies entirely inside the set of states
    that cannot reach a fixed point, and that set is closed under successors,
    so Tarjan on the induced subgraph finds them correctly.

    Returns list of lists of state ints.
    """
    is_fp = (change_mask == 0)
    fps = np.flatnonzero(is_fp)
    attractors = [[int(s)] for s in fps]

    if fps.size:
        reach_fp = _backward_closure(change_mask, is_fp)
        if reach_fp.all():
            return attractors                       # fast path, no cycles
        residual = np.flatnonzero(~reach_fp)
    else:
        residual = R.ALL_STATES.copy()

    attractors.extend(_terminal_sccs_on_subset(change_mask, residual))
    return attractors


def _terminal_sccs_on_subset(change_mask, subset):
    """Tarjan (iterative, via networkx) restricted to `subset`, returning only
    SCCs with no edge leaving the component."""
    import networkx as nx

    sub = set(int(s) for s in subset.tolist())
    g = nx.DiGraph()
    g.add_nodes_from(sub)
    for s in sub:
        cm = int(change_mask[s])
        i = 0
        while cm:
            if cm & 1:
                t = s ^ (1 << i)
                if t in sub:
                    g.add_edge(s, t)
            cm >>= 1
            i += 1

    out = []
    for comp in nx.strongly_connected_components(g):
        if all(succ in comp for s in comp for succ in g.successors(s)):
            out.append(sorted(comp))
    return out


def attractor_basins_async(change_mask, attractors):
    """For each attractor, the set of states that can reach it. States able to
    reach more than one attractor are genuinely bistable under asynchronous
    updating - that is where the race lives, so it is reported, not hidden."""
    basins = []
    for att in attractors:
        seed = np.zeros(R.N_STATES, dtype=bool)
        seed[np.array(att, dtype=np.int64)] = True
        basins.append(_backward_closure(change_mask, seed))
    return basins


def forward_reachable(change_mask, start_state):
    """All states reachable from `start_state` in the asynchronous STG."""
    reach = np.zeros(R.N_STATES, dtype=bool)
    reach[start_state] = True
    frontier = np.array([start_state], dtype=np.int64)
    while frontier.size:
        new = []
        for i in range(R.N_INTERNAL):
            has_edge = ((change_mask[frontier] >> i) & 1).astype(bool)
            if not has_edge.any():
                continue
            tgt = frontier[has_edge] ^ (1 << i)
            tgt = tgt[~reach[tgt]]
            if tgt.size:
                reach[tgt] = True
                new.append(tgt)
        frontier = np.unique(np.concatenate(new)) if new else np.array([], dtype=np.int64)
    return reach


def fate_from(change_mask, start_state):
    """Exact outcome analysis from one initial state.

    Returns (classes, deterministic, has_cycle) where `classes` is the set of
    biological classes of the attractors reachable from `start_state`.

    Exact, not sampled: if only one class is reachable the outcome is settled
    and no simulation is needed. Simulation is only required when more than one
    class is reachable, which is precisely when the update order decides.
    """
    reach = forward_reachable(change_mask, start_state)
    is_fp = (change_mask == 0) & reach
    fps = np.flatnonzero(is_fp)

    # cycle check: does every reachable state reach a reachable fixed point?
    has_cycle = True
    if fps.size:
        cover = _backward_closure(change_mask, is_fp)
        has_cycle = not bool((reach & ~cover).sum() == 0)

    classes = {R.classify_state(int(s)) for s in fps}
    return classes, (len(classes) == 1), has_cycle


def attractor_id_map(attractors):
    """state -> attractor index, or -1 if the state is transient."""
    amap = np.full(R.N_STATES, -1, dtype=np.int16)
    for aid, att in enumerate(attractors):
        amap[np.array(att, dtype=np.int64)] = aid
    return amap


# --------------------------------------------------------------------------
# Stochastic (random-order asynchronous) simulation
# --------------------------------------------------------------------------

#: The Thoeris cascade nodes. In an uninfected cell every one of these is off.
_CASCADE = ["ThsB1_active", "ThsB2_active", "signal_synthesised",
            "signal_available", "signal_above_threshold", "ThsA_SLOG_occupied",
            "ThsA_filament", "ThsA_NADase_active"]


def resting_state():
    """The canonical uninfected cell: NAD+ sufficient, Thoeris wholly off.

    This is the biologically correct starting point for "a normal cell meets a
    phage", and it is the ensemble the flip criterion is evaluated on.
    """
    return np.array([R.pack(NAD_sufficient=True)], dtype=np.int64)


def metabolic_variation_states(rng, n):
    """Resting cells differing only in metabolic condition: NAD+ at L0 or L1,
    Thoeris cascade off, nothing committed.

    This is the defensible randomised ensemble. It varies the one thing that
    plausibly differs between individual uninfected cells and leaves the
    defence system where it actually sits before infection: off.
    """
    s = np.zeros(n, dtype=np.int64)
    at_L0 = rng.integers(0, 2, size=n).astype(bool)
    s |= at_L0.astype(np.int64) << R.IDX["NAD_sufficient"]
    return s


def mixed_cascade_states(rng, n):
    """DIAGNOSTIC ONLY - not a biological ensemble, and NOT used for flips.

    Uniform-random cascade nodes with an uncommitted NAD+ ladder. Roughly half
    these states have ThsA_NADase_active already set, which drives the NAD+
    ladder to the absorbing latch irrespective of environment; occupancy under
    this ensemble sits near 0.5-0.6 even for an UNINFECTED cell, which is an
    artefact of the sampling and not a property of the system.

    It is retained and reported because it quantifies one real thing: how much
    of the state space is already past the point at which interception can
    still help. It must not be read as a probability of aborting.
    """
    s = rng.integers(0, 1 << R.N_INTERNAL, size=n, dtype=np.int64)
    for name in ("NAD_sufficient", "NAD_depleted", "NAD_past_no_return",
                 "abort_succeeds"):
        s &= ~np.int64(1 << R.IDX[name])
    lvl = rng.integers(0, 3, size=n)
    s |= (lvl == 0).astype(np.int64) << R.IDX["NAD_sufficient"]
    s |= (lvl == 2).astype(np.int64) << R.IDX["NAD_depleted"]
    return s.astype(np.int64)


def stochastic_occupancy(change_mask, amap, init_states, rng, max_steps=4000):
    """Random-order asynchronous simulation, vectorised across trajectories.

    At each step every live trajectory picks one node uniformly at random and
    updates it if that node's value would change. A trajectory is absorbed when
    it enters a state belonging to an attractor.

    Returns (counts per attractor, n_unabsorbed).
    """
    s = init_states.copy()
    n_att = int(amap.max()) + 1 if amap.max() >= 0 else 0
    counts = np.zeros(max(n_att, 1), dtype=np.int64)

    live = np.ones(s.shape, dtype=bool)
    # absorb any initial states that already sit in an attractor
    hit = amap[s] >= 0
    if hit.any():
        np.add.at(counts, amap[s[hit]], 1)
        live &= ~hit

    for _ in range(max_steps):
        if not live.any():
            break
        idx = np.flatnonzero(live)
        cur = s[idx]
        node = rng.integers(0, R.N_INTERNAL, size=idx.size)
        changes = ((change_mask[cur] >> node) & 1).astype(bool)
        cur = np.where(changes, cur ^ (np.int64(1) << node), cur)
        s[idx] = cur

        a = amap[cur]
        done = a >= 0
        if done.any():
            np.add.at(counts, a[done], 1)
            live[idx[done]] = False

    return counts, int(live.sum())


# --------------------------------------------------------------------------
# Convenience: full analysis of one (environment, architecture, perturbation)
# --------------------------------------------------------------------------

def analyse(env, arch, forced=None):
    """Returns a dict with synchronous and asynchronous attractors and their
    biological classes for one case."""
    nxt, change = R.next_state_table(env, arch, forced)

    s_att, s_bas = sync_attractors(nxt)
    a_att = async_attractors(change)

    return {
        "next_state": nxt,
        "change_mask": change,
        "sync_attractors": s_att,
        "sync_basins": s_bas,
        "sync_classes": [R.classify_attractor(a) for a in s_att],
        "async_attractors": a_att,
        "async_classes": [R.classify_attractor(a) for a in a_att],
    }


def class_fractions(counts, classes):
    """Collapse per-attractor counts into per-class fractions."""
    total = counts.sum()
    out = {}
    for c, n in zip(classes, counts):
        out[c] = out.get(c, 0) + int(n)
    if total:
        out = {k: v / total for k, v in out.items()}
    return out
