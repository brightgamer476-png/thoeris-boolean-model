#!/usr/bin/env python3
"""
Single and double perturbation scan across every environment and both
sensor architectures.

Perturbations
-------------
Every one of the 13 internal nodes is forced to 0 (knockout) and to 1
(constitutive activation), one at a time; then every pair of internal nodes in
all four direction combinations. The 6 free inputs are NOT perturbed: forcing
an input is identical to moving to a different environment, and all 64
environments are already enumerated, so perturbing them would double-count the
environment axis rather than add information.

  singles : 13 x 2                 =  26
  doubles : C(13,2) x 4 = 78 x 4   = 312
  per environment and architecture =  338
  total                            =  338 x 64 x 2 = 43,264 cases

Flip criterion (Checkpoint 1 decision D6, fixed before this script was run)
---------------------------------------------------------------------------
A perturbation flips an environment if, without it, abort occupancy from the
resting cell is below f = 0.5, and with it that occupancy is at or above
f = 0.5. The same f is used for every environment and both architectures.

Occupancy from the resting cell is computed EXACTLY rather than by sampling:
the set of attractors reachable from the resting state is enumerated on the
asynchronous transition graph, and simulation is invoked only where more than
one outcome class is reachable (i.e. where the update order genuinely decides).
This is stricter than sampling, not looser.

Counter-arm specificity is the column the project exists to produce, so it is
computed per perturbation and reported first.

Writes: results/perturbations_ranked.csv
        results/perturbation_by_environment.csv   (long form, for the heatmap)
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R, engine as E          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)

SEED = 20261207
FLIP_THRESHOLD_F = 0.5
N_TRAJ_IF_AMBIGUOUS = 2000

RESTING = int(R.pack(NAD_sufficient=True))

ARM_ORDER = ["sensor_blocker", "sponge", "glycosidase"]


def abort_occupancy_resting(change_mask, rng):
    """Exact where possible, sampled only when genuinely ambiguous."""
    classes, deterministic, has_cycle = E.fate_from(change_mask, RESTING)
    if deterministic:
        cls = next(iter(classes)) if classes else "none"
        return (1.0 if cls == "abort_succeeds" else 0.0), True, has_cycle
    atts = E.async_attractors(change_mask)
    amap = E.attractor_id_map(atts)
    acls = [R.classify_attractor(a) for a in atts]
    init = np.full(N_TRAJ_IF_AMBIGUOUS, RESTING, dtype=np.int64)
    counts, _ = E.stochastic_occupancy(change_mask, amap, init, rng)
    frac = E.class_fractions(counts, acls)
    return frac.get("abort_succeeds", 0.0), False, has_cycle


def perturbation_list():
    nodes = R.INTERNAL
    out = []
    for n in nodes:
        for v in (0, 1):
            out.append(((n, v),))
    for a, b in itertools.combinations(nodes, 2):
        for va in (0, 1):
            for vb in (0, 1):
                out.append(((a, va), (b, vb)))
    return out


def label(p):
    return " + ".join(f"{n}={'ON' if v else 'OFF'}" for n, v in p)


def main():
    rng = np.random.default_rng(SEED)
    perts = perturbation_list()
    envs = R.all_environments()
    print(f"perturbations per environment: {len(perts)} "
          f"({sum(1 for p in perts if len(p) == 1)} single, "
          f"{sum(1 for p in perts if len(p) == 2)} double)")
    print(f"total cases: {len(perts) * len(envs) * len(R.ARCHITECTURES):,}")
    print(f"flip threshold f = {FLIP_THRESHOLD_F}, seed = {SEED}\n")

    # ---- baselines -------------------------------------------------------
    baseline = {}
    for arch in R.ARCHITECTURES:
        for env in envs:
            _, change = R.next_state_table(env, arch)
            occ, det, cyc = abort_occupancy_resting(change, rng)
            baseline[(arch, env.code)] = occ

    rows = []
    t0 = time.time()
    done = 0
    for arch in R.ARCHITECTURES:
        for env in envs:
            base = baseline[(arch, env.code)]
            arms = env.counter_arms()
            for p in perts:
                forced = {n: v for n, v in p}
                _, change = R.next_state_table(env, arch, forced)
                occ, det, cyc = abort_occupancy_resting(change, rng)
                rows.append(dict(
                    architecture=arch,
                    env_code=env.code,
                    infection=int(env.phage_infection),
                    recognised=int(env.capsid_epitope_B1 or env.capsid_epitope_B2),
                    counter_arms="|".join(arms) or "none",
                    perturbation=label(p),
                    order=len(p),
                    baseline_abort=base,
                    perturbed_abort=occ,
                    flip=bool(base < FLIP_THRESHOLD_F <= occ),
                    reverse_flip=bool(occ < FLIP_THRESHOLD_F <= base),
                    deterministic=det,
                    cycle_in_reach=cyc,
                ))
                done += 1
            if done % 6760 == 0:
                print(f"  {done:,} cases  ({time.time()-t0:.0f}s)")

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(RESULTS, "perturbation_by_environment.csv"), index=False, lineterminator="\n")
    print(f"\nscan complete in {time.time()-t0:.0f}s\n")

    # ---- rank ------------------------------------------------------------
    # Only infected environments can be "rescued"; uninfected ones are the
    # negative control and are excluded from the flip counts.
    inf = df[df.infection == 1].copy()

    def arm_profile(g):
        """Which counter-arm sets this perturbation rescues."""
        rescued = set()
        for arms, sub in g.groupby("counter_arms"):
            if sub.flip.any():
                rescued.add(arms)
        return rescued

    recs = []
    for (arch, pert, order), g in inf.groupby(["architecture", "perturbation", "order"]):
        flips = int(g.flip.sum())
        rescued = arm_profile(g)
        # per-arm rescue: does it flip any environment carrying this arm?
        per_arm = {}
        for arm in ARM_ORDER:
            sub = g[g.counter_arms.str.contains(arm, regex=False)]
            per_arm[f"rescues_{arm}"] = bool(sub.flip.any()) if len(sub) else False
        recs.append(dict(
            architecture=arch,
            perturbation=pert,
            order=order,
            environments_flipped=flips,
            environments_tested=len(g),
            reverse_flips=int(g.reverse_flip.sum()),
            all_deterministic=bool(g.deterministic.all()),
            **per_arm,
            counter_arm_sets_rescued="|".join(sorted(rescued)) if rescued else "none",
        ))

    rank = pd.DataFrame(recs)
    rank["counter_arm_specificity"] = rank.apply(
        lambda r: "|".join(a for a in ARM_ORDER if r[f"rescues_{a}"]) or "none", axis=1)
    rank["n_arms_rescued"] = rank[[f"rescues_{a}" for a in ARM_ORDER]].sum(axis=1)
    rank["arm_specific"] = (rank.n_arms_rescued > 0) & (rank.n_arms_rescued < len(ARM_ORDER))
    rank = rank.sort_values(
        ["environments_flipped", "arm_specific", "order"],
        ascending=[False, False, True]).reset_index(drop=True)
    rank.to_csv(os.path.join(RESULTS, "perturbations_ranked.csv"), index=False, lineterminator="\n")

    # ---- report ----------------------------------------------------------
    for arch in R.ARCHITECTURES:
        r = rank[rank.architecture == arch]
        print(f"=== {arch} ===")
        print(f"  perturbations flipping >=1 environment: "
              f"{int((r.environments_flipped > 0).sum())} / {len(r)}")
        print(f"  counter-arm-SPECIFIC perturbations    : {int(r.arm_specific.sum())}")
        print(f"  any reverse flips (defence broken)    : "
              f"{int((r.reverse_flips > 0).sum())}")
        print("\n  top single perturbations:")
        top = r[r.order == 1].head(10)
        print(top[["perturbation", "environments_flipped",
                   "counter_arm_specificity"]].to_string(index=False)
              .replace("\n", "\n    "))
        print("\n  counter-arm specificity profiles among SINGLE perturbations:")
        prof = (r[r.order == 1].groupby("counter_arm_specificity")
                .agg(n=("perturbation", "size"),
                     max_flips=("environments_flipped", "max")))
        print(prof.to_string().replace("\n", "\n    "))
        print()


if __name__ == "__main__":
    main()
