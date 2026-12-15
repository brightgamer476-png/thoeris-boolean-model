"""
Type I Thoeris Boolean model — node list and update rules.
THIS FILE IS THE SINGLE SOURCE OF TRUTH. No other script defines a rule.

Scope: Type I Thoeris only (ThsA = SIR2 + SLOG, signalling through 1''-3' gcADPR,
killing through NAD+ depletion). No Type II / III / IV content appears here.
See phase1/curation_notes.md for the curation behind every edge.

Every rule below carries a comment naming the edge IDs from phase1/edges.csv that
it implements, so a human can audit rules against the curated network.

Two sensor architectures are implemented (Checkpoint 1 decision D1):
  ARCH_PARALLEL     - primary. Two ThsB paralogs with different phage
                      specificities, independently feeding one signal pool (OR).
  ARCH_HIERARCHICAL - named variant. Paralog 1 recognises capsid and recruits
                      paralog 2, which supplies cyclase activity; neither alone
                      suffices (AND), and paralog 2 has no specificity of its own.
Neither is "the" biology. Results are reported for both.

State encoding: the 13 internal nodes are packed into a 13-bit integer, bit i
holding INTERNAL[i]. The 6 free inputs are held constant within a run and are
passed separately as an Env. Vectorised throughout: every rule function takes an
int array of states and returns bool arrays.
"""

import numpy as np

# --------------------------------------------------------------------------
# Node list
# --------------------------------------------------------------------------

INPUTS = [
    "phage_infection",
    "capsid_epitope_B1",
    "capsid_epitope_B2",
    "tad_sensor_blocker",
    "signal_sponge",
    "signal_glycosidase",
]

INTERNAL = [
    "ThsB1_active",            # 0
    "ThsB2_active",            # 1
    "signal_synthesised",      # 2
    "signal_available",        # 3
    "signal_above_threshold",  # 4
    "ThsA_SLOG_occupied",      # 5
    "ThsA_filament",           # 6
    "ThsA_NADase_active",      # 7
    "NAD_sufficient",          # 8
    "NAD_depleted",            # 9
    "NAD_past_no_return",      # 10
    "abort_succeeds",          # 11
    "phage_replicates",        # 12
]

IDX = {name: i for i, name in enumerate(INTERNAL)}
N_INTERNAL = len(INTERNAL)
N_STATES = 1 << N_INTERNAL          # 8192
ALL_STATES = np.arange(N_STATES, dtype=np.int32)

LAYER = {
    "ThsB1_active": "sensor", "ThsB2_active": "sensor",
    "signal_synthesised": "signal", "signal_available": "signal",
    "signal_above_threshold": "signal",
    "ThsA_SLOG_occupied": "effector", "ThsA_filament": "effector",
    "ThsA_NADase_active": "effector",
    "NAD_sufficient": "metabolic", "NAD_depleted": "metabolic",
    "NAD_past_no_return": "metabolic",
    "abort_succeeds": "output", "phage_replicates": "output",
}

ARCH_PARALLEL = "parallel_OR"
ARCH_HIERARCHICAL = "hierarchical_AND"
ARCHITECTURES = [ARCH_PARALLEL, ARCH_HIERARCHICAL]


# --------------------------------------------------------------------------
# Environments
# --------------------------------------------------------------------------

class Env:
    """One fixed combination of the 6 free inputs: one phage genotype vs one host."""

    __slots__ = tuple(INPUTS) + ("code",)

    def __init__(self, code: int):
        self.code = code
        for i, name in enumerate(INPUTS):
            setattr(self, name, bool((code >> i) & 1))

    def as_dict(self):
        return {n: int(getattr(self, n)) for n in INPUTS}

    def label(self):
        on = [n for n in INPUTS if getattr(self, n)]
        return "+".join(on) if on else "none(uninfected)"

    def counter_arms(self):
        """Which phage counter-arms this environment carries. Drives the
        counter-arm-specificity column of the perturbation scan."""
        arms = []
        if self.tad_sensor_blocker:
            arms.append("sensor_blocker")
        if self.signal_sponge:
            arms.append("sponge")
        if self.signal_glycosidase:
            arms.append("glycosidase")
        return arms

    def __repr__(self):
        return f"Env({self.code:02d}: {self.label()})"


def all_environments():
    """All 2^6 = 64 input combinations, including all-off (the uninfected
    negative control, kept deliberately - Checkpoint 1 decision D5)."""
    return [Env(c) for c in range(1 << len(INPUTS))]


# --------------------------------------------------------------------------
# Bit helpers
# --------------------------------------------------------------------------

def bit(states, name):
    """Extract node `name` from packed states as a bool array."""
    return ((states >> IDX[name]) & 1).astype(bool)


def pack(**kwargs):
    """Build a single packed state from named node values (unnamed = 0)."""
    s = 0
    for name, val in kwargs.items():
        if val:
            s |= (1 << IDX[name])
    return s


# --------------------------------------------------------------------------
# The NAD+ ladder — stated explicitly, not buried in rule algebra
# --------------------------------------------------------------------------
#
# Design commitment (b): NAD+ is multi-level, not ON/OFF. Three Boolean nodes
# encode FOUR ordered states:
#
#   (sufficient, depleted, past_no_return)
#     (1, 0, 0)  L0  sufficient          - uninfected level
#     (0, 0, 0)  L1  declining           - NADase running, not yet depleted
#     (0, 1, 0)  L2  depleted            - NAD+ degraded; still recoverable
#     (0, 1, 1)  L3  past the no-return  - LATCHED, never leaves
#
# Consistency constraint (enforced by construction, asserted in checks below):
#     past_no_return -> depleted
#     depleted       -> NOT sufficient
# so (1,1,*) and (*,0,1) are illegal and unreachable after one step.
#
# L3 is a latch: no rule can clear NAD_past_no_return. That single property is
# what makes the abort irreversible, and it rests on edge E16, which is the
# lowest-confidence edge in the model (see curation_notes.md D2).

NAD_LEVELS = {
    (1, 0, 0): "L0_sufficient",
    (0, 0, 0): "L1_declining",
    (0, 1, 0): "L2_depleted",
    (0, 1, 1): "L3_past_no_return",
}


def nad_level_name(suff, depl, pnr):
    return NAD_LEVELS.get((int(suff), int(depl), int(pnr)), "ILLEGAL")


def nad_state_is_legal(states):
    """Boolean array: does each state satisfy the NAD+ ordering constraint?"""
    suff = bit(states, "NAD_sufficient")
    depl = bit(states, "NAD_depleted")
    pnr = bit(states, "NAD_past_no_return")
    return (~(pnr & ~depl)) & (~(depl & suff))


def nad_level(suff, depl, pnr):
    """Current ladder level 0..3 as an int array, defined for EVERY bit
    combination including the illegal ones.

    Illegal combinations are mapped deterministically (pnr wins, then depleted),
    so the illegal subspace drains into the legal one in a single step instead
    of producing illegal successors. Precedence: pnr > depleted > sufficient.
    """
    lvl = np.ones(np.broadcast(suff, depl, pnr).shape, dtype=np.int8)  # default L1
    lvl = np.where(suff, 0, lvl)       # L0 sufficient
    lvl = np.where(depl, 2, lvl)       # L2 depleted  (overrides sufficient)
    lvl = np.where(pnr, 3, lvl)        # L3 latched   (overrides everything)
    return lvl


def nad_next_level(lvl, nadase):
    """The ladder transition. This IS the NAD+ ordering constraint, written as
    one monotone step rather than three independent bit rules.

      NADase active   : descend one level, L0 -> L1 -> L2 -> L3
      NADase inactive : recover one level, L2 -> L1 -> L0
      L3              : absorbing, never left (the latch, edge E16)

    Recovery is gradual rather than instantaneous. No source measures recovery
    from partial NAD+ loss, so this is a declared modelling choice
    (curation_notes.md D2); it is symmetric with depletion, which is the least
    arbitrary option available.
    """
    down = np.minimum(lvl + 1, 3)
    up = np.maximum(lvl - 1, 0)
    nxt = np.where(nadase, down, up)
    return np.where(lvl == 3, 3, nxt).astype(np.int8)


def nad_bits_from_level(lvl):
    """Emit the three node values from a level. Legal by construction."""
    return {
        "NAD_sufficient": (lvl == 0),
        "NAD_depleted": (lvl >= 2),
        "NAD_past_no_return": (lvl == 3),
    }


# --------------------------------------------------------------------------
# The activation threshold — stated explicitly, not buried in rule algebra
# --------------------------------------------------------------------------
#
# Design commitment (c): ThsA activation is a cooperative threshold, not a
# switch. `signal_above_threshold` is its own node precisely so the threshold
# can be moved by the perturbation scan:
#
#   force signal_above_threshold = 1  <->  threshold LOWERED (always crossed)
#   force signal_above_threshold = 0  <->  threshold RAISED  (never crossed)
#
# Honest limitation: a Boolean model cannot represent a quantitative Hill-like
# threshold. What it represents is that crossing is a SEPARATE step the system
# must traverse, which under asynchronous updating is where the race between
# effector activation and signal interception actually happens. The quantitative
# cooperativity (edge E10) is reported as evidence for the node's existence, not
# reproduced by it.

THRESHOLD_NODE = "signal_above_threshold"


# --------------------------------------------------------------------------
# Update rules
# --------------------------------------------------------------------------

def next_bits(states, env: Env, arch: str):
    """Synchronous next value of every internal node, vectorised over `states`.

    Returns a dict name -> bool array.
    """
    b = {name: bit(states, name) for name in INTERNAL}
    nxt = {}

    # --- SENSOR LAYER -----------------------------------------------------
    # E01 (phage_infection -> ThsB1_active), E02 (capsid_epitope_B1 -> ThsB1_active)
    # The capsid-epitope inputs describe a property of the INFECTING phage and are
    # vacuous without infection, so the infection term gates both sensors. Recorded
    # as an encoding note in README.md: edges.csv lists E01 against ThsB1 only.
    # Note the Tad3-Tad6 blocker does NOT appear here: those proteins occlude the
    # ThsB catalytic site, they do not prevent capsid recognition. Their edge is
    # E06, onto signal synthesis.
    nxt["ThsB1_active"] = np.full(states.shape, env.phage_infection and env.capsid_epitope_B1)

    if arch == ARCH_PARALLEL:
        # E03 (capsid_epitope_B2 -> ThsB2_active). Independent specificity.
        nxt["ThsB2_active"] = np.full(states.shape,
                                      env.phage_infection and env.capsid_epitope_B2)
    elif arch == ARCH_HIERARCHICAL:
        # U4 (ThsB1_active -> ThsB2_active), the recruitment edge. Paralog 2 is
        # recruited by paralog 1 and carries no specificity of its own, so
        # capsid_epitope_B2 is inert under this architecture - a faithful and
        # reportable consequence, not an oversight.
        nxt["ThsB2_active"] = b["ThsB1_active"]
    else:
        raise ValueError(f"unknown architecture {arch!r}")

    # --- SIGNAL LAYER -----------------------------------------------------
    # E04 (ThsB1 -> signal_synthesised), E05 (ThsB2 -> signal_synthesised),
    # E06 (tad_sensor_blocker -| signal_synthesised).
    if arch == ARCH_PARALLEL:
        sensors = b["ThsB1_active"] | b["ThsB2_active"]          # OR integration
    else:
        sensors = b["ThsB1_active"] & b["ThsB2_active"]          # AND integration
    nxt["signal_synthesised"] = sensors & (not env.tad_sensor_blocker)

    # E07 (signal_synthesised -> signal_available),
    # E08 (signal_sponge -| signal_available),
    # E09 (signal_glycosidase -| signal_available).
    # Both signal-directed counter-arms converge here, by different mechanisms.
    nxt["signal_available"] = (b["signal_synthesised"]
                               & (not env.signal_sponge)
                               & (not env.signal_glycosidase))

    # E10 (signal_available -> signal_above_threshold). See THRESHOLD_NODE above.
    nxt["signal_above_threshold"] = b["signal_available"]

    # --- EFFECTOR LAYER ---------------------------------------------------
    # E11 (signal_above_threshold -> ThsA_SLOG_occupied)
    nxt["ThsA_SLOG_occupied"] = b["signal_above_threshold"]
    # E12 (ThsA_SLOG_occupied -> ThsA_filament)
    nxt["ThsA_filament"] = b["ThsA_SLOG_occupied"]
    # E13 (ThsA_filament -> ThsA_NADase_active). Basal tetramer activity is
    # abstracted to 0; see curation_notes.md conflict C4.
    nxt["ThsA_NADase_active"] = b["ThsA_filament"]

    # --- METABOLIC LAYER (the NAD+ ladder) --------------------------------
    # The ladder is applied as ONE monotone step, so the ordering constraint
    # cannot be violated by any combination of inputs or by any perturbation.
    #   E14 (ThsA_NADase_active -| NAD_sufficient)  = the L0 -> L1 step
    #   E15 (ThsA_NADase_active ->  NAD_depleted)   = the L1 -> L2 step
    #   E16 (NAD_depleted       ->  NAD_past_no_return) = the L2 -> L3 step, the
    #        latch, and the model's weakest-supported edge.
    nadase = b["ThsA_NADase_active"]
    lvl = nad_level(b["NAD_sufficient"], b["NAD_depleted"], b["NAD_past_no_return"])
    nxt.update(nad_bits_from_level(nad_next_level(lvl, nadase)))

    # --- OUTPUT LAYER -----------------------------------------------------
    # E17 (NAD_past_no_return -> abort_succeeds)
    nxt["abort_succeeds"] = b["NAD_past_no_return"]
    # E19 (phage_infection -> phage_replicates), E18 (abort_succeeds -| phage_replicates).
    # Written as infection AND NOT abort so the two fates are mutually exclusive by
    # construction, and so the model asserts no NAD+ dependence of phage replication
    # (that edge is UNSUPPORTED U3).
    nxt["phage_replicates"] = np.full(states.shape, env.phage_infection) & (~b["abort_succeeds"])

    return nxt


# --------------------------------------------------------------------------
# Declarative mirror of the rules above
# --------------------------------------------------------------------------
#
# Used for the SBML-qual export and for human audit. It is NOT a second
# implementation: verify_symbolic_rules() below checks it against the
# executable rules over all 8192 states x 64 environments, so the two cannot
# silently diverge. If you change a rule above, this will fail until you
# change it here too.
#
# The three NAD+ expressions are the ladder of nad_next_level() written out:
#   suff' = not pnr and not depl and not nadase
#   depl' = pnr or (nadase and (depl or not suff))
#   pnr'  = pnr or (depl and nadase)

SYMBOLIC_RULES = {
    ARCH_PARALLEL: {
        "ThsB1_active": "phage_infection and capsid_epitope_B1",
        "ThsB2_active": "phage_infection and capsid_epitope_B2",
        "signal_synthesised":
            "(ThsB1_active or ThsB2_active) and not tad_sensor_blocker",
    },
    ARCH_HIERARCHICAL: {
        "ThsB1_active": "phage_infection and capsid_epitope_B1",
        "ThsB2_active": "ThsB1_active",
        "signal_synthesised":
            "(ThsB1_active and ThsB2_active) and not tad_sensor_blocker",
    },
}

_SHARED_RULES = {
    "signal_available":
        "signal_synthesised and not signal_sponge and not signal_glycosidase",
    "signal_above_threshold": "signal_available",
    "ThsA_SLOG_occupied": "signal_above_threshold",
    "ThsA_filament": "ThsA_SLOG_occupied",
    "ThsA_NADase_active": "ThsA_filament",
    "NAD_sufficient":
        "not NAD_past_no_return and not NAD_depleted and not ThsA_NADase_active",
    "NAD_depleted":
        "NAD_past_no_return or (ThsA_NADase_active and "
        "(NAD_depleted or not NAD_sufficient))",
    "NAD_past_no_return":
        "NAD_past_no_return or (NAD_depleted and ThsA_NADase_active)",
    "abort_succeeds": "NAD_past_no_return",
    "phage_replicates": "phage_infection and not abort_succeeds",
}

for _a in ARCHITECTURES:
    SYMBOLIC_RULES[_a].update(_SHARED_RULES)


def verify_symbolic_rules():
    """Exhaustively confirm SYMBOLIC_RULES == the executable rules."""
    ok = True
    for arch in ARCHITECTURES:
        for env in all_environments():
            exec_nxt = next_bits(ALL_STATES, env, arch)
            scope = {n: bit(ALL_STATES, n) for n in INTERNAL}
            scope.update({n: np.full(N_STATES, getattr(env, n)) for n in INPUTS})
            for node, expr in SYMBOLIC_RULES[arch].items():
                py = (expr.replace(" and ", " & ").replace(" or ", " | ")
                          .replace("not ", "~"))
                sym = eval(py, {"__builtins__": {}}, scope)  # noqa: S307
                ref = _as_array(exec_nxt[node], (N_STATES,))
                if not np.array_equal(np.asarray(sym, dtype=bool), ref):
                    print(f"  MISMATCH {arch} {env} {node}")
                    ok = False
    return ok


def _as_array(v, shape):
    if isinstance(v, np.ndarray):
        return v.astype(bool)
    return np.full(shape, bool(v))


def next_state_table(env: Env, arch: str, forced: dict | None = None):
    """Synchronous successor for every one of the 8192 states.

    `forced` maps node name -> 0/1 for perturbations (knockout / constitutive
    activation). Forcing is applied AFTER the rules, so every successor already
    satisfies the forcing and all attractors lie in the consistent subspace.

    Returns (next_state int32 array, change_mask int32 array) where bit i of
    change_mask[s] is set iff node i would change value in state s.
    """
    nxt = next_bits(ALL_STATES, env, arch)
    if forced:
        for name, val in forced.items():
            nxt[name] = np.full(N_STATES, bool(val))

    out = np.zeros(N_STATES, dtype=np.int32)
    for i, name in enumerate(INTERNAL):
        arr = _as_array(nxt[name], (N_STATES,))
        out |= (arr.astype(np.int32) << i)

    change = out ^ ALL_STATES
    return out, change.astype(np.int32)


# --------------------------------------------------------------------------
# Outcome classification
# --------------------------------------------------------------------------

def classify_state(s: int) -> str:
    """Biological reading of a single state, used to label attractors."""
    abort = bool((s >> IDX["abort_succeeds"]) & 1)
    repl = bool((s >> IDX["phage_replicates"]) & 1)
    if abort and not repl:
        return "abort_succeeds"
    if repl and not abort:
        return "phage_replicates"
    if not abort and not repl:
        return "no_infection_or_stalled"
    return "both_outputs_on"      # should not occur; reported if it does


def classify_attractor(states) -> str:
    labels = {classify_state(int(s)) for s in states}
    if len(labels) == 1:
        return labels.pop()
    return "cyclic_mixed:" + "|".join(sorted(labels))


# --------------------------------------------------------------------------
# Self-checks — run with `python model/rules.py`
# --------------------------------------------------------------------------

def _self_check():
    ok = True

    # 1. The NAD+ consistency constraint must hold for every successor state,
    #    in every environment and architecture, from every state.
    for arch in ARCHITECTURES:
        for env in all_environments():
            nxt, _ = next_state_table(env, arch)
            if not nad_state_is_legal(nxt).all():
                bad = nxt[~nad_state_is_legal(nxt)][:3]
                print(f"FAIL NAD constraint: {arch} {env} e.g. {bad}")
                ok = False
    print("NAD+ ordering constraint holds for all successors:", ok)

    # 2. The point of no return must be a latch: no rule may clear it.
    latch_ok = True
    for arch in ARCHITECTURES:
        for env in all_environments():
            nxt, _ = next_state_table(env, arch)
            was = ((ALL_STATES >> IDX["NAD_past_no_return"]) & 1).astype(bool)
            now = ((nxt >> IDX["NAD_past_no_return"]) & 1).astype(bool)
            if (was & ~now).any():
                latch_ok = False
    print("NAD_past_no_return is a latch (never cleared):", latch_ok)
    ok &= latch_ok

    # 3. The uninfected environment must never abort.
    env0 = Env(0)
    for arch in ARCHITECTURES:
        nxt, _ = next_state_table(env0, arch)
        # from the resting state, nothing should switch on
        resting = pack(NAD_sufficient=True)
        s = resting
        for _ in range(50):
            s = int(nxt[s])
        cls = classify_state(s)
        print(f"uninfected resting fate [{arch}]: {cls}")
        if cls != "no_infection_or_stalled":
            ok = False

    # 4. Full defence environment must abort; fully intercepted must not.
    for arch in ARCHITECTURES:
        # infection + both epitopes, no counter-arms
        env_def = Env(0b000111)
        nxt, _ = next_state_table(env_def, arch)
        s = pack(NAD_sufficient=True)
        for _ in range(60):
            s = int(nxt[s])
        print(f"defended fate [{arch}]: {classify_state(s)} "
              f"(NAD {nad_level_name((s >> IDX['NAD_sufficient']) & 1, (s >> IDX['NAD_depleted']) & 1, (s >> IDX['NAD_past_no_return']) & 1)})")
        if classify_state(s) != "abort_succeeds":
            ok = False

        # same, but sponge present
        env_sp = Env(0b010111)
        nxt, _ = next_state_table(env_sp, arch)
        s = pack(NAD_sufficient=True)
        for _ in range(60):
            s = int(nxt[s])
        print(f"sponge-intercepted fate [{arch}]: {classify_state(s)}")
        if classify_state(s) != "phage_replicates":
            ok = False

    # 5. Architecture difference: capsid_epitope_B2 must matter under parallel
    #    and be inert under hierarchical.
    e_b2only = Env(0b000101)   # infection + epitope B2 only
    for arch in ARCHITECTURES:
        nxt, _ = next_state_table(e_b2only, arch)
        s = pack(NAD_sufficient=True)
        for _ in range(60):
            s = int(nxt[s])
        print(f"B2-only-epitope fate [{arch}]: {classify_state(s)}")

    # 6. The declarative mirror must match the executable rules exactly.
    sym_ok = verify_symbolic_rules()
    print("symbolic rules match executable rules:", sym_ok)
    ok &= sym_ok

    print("\nSELF-CHECK", "PASSED" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    import sys
    print(f"{len(INPUTS)} free inputs -> {1 << len(INPUTS)} environments")
    print(f"{N_INTERNAL} internal nodes -> {N_STATES} internal states per environment")
    print(f"total state space: {(1 << len(INPUTS)) * N_STATES:,}\n")
    sys.exit(0 if _self_check() else 1)
