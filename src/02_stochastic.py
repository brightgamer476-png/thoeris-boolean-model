#!/usr/bin/env python3
"""
Probabilistic attractor occupancy under random-order asynchronous updating.

Why this script carries the weight of the analysis
--------------------------------------------------
The exhaustive attractor inventory (01_attractors.py) turns out to discriminate
environments only weakly, and for a structural reason worth stating plainly:
NAD_past_no_return is an absorbing latch, so `abort_succeeds` is a reachable
attractor in almost every environment - including the uninfected one - simply
because some states in the enumerated space already have the effector running.
Whether a cell actually aborts is therefore a question about BASINS and
occupancy, not about which attractors exist.

Two initial-state ensembles are reported, because they answer different questions:

  resting     a single canonical uninfected cell (NAD+ sufficient, Thoeris
              wholly off) meeting the environment. THIS IS THE FLIP BASIS.

  metabolic   resting cells differing only in NAD+ level (L0 or L1). Varies the
              one thing that plausibly differs between uninfected cells, and
              leaves the defence system where it sits before infection: off.
              Reported as a robustness check on `resting`.

  mixed       DIAGNOSTIC ONLY. Uniform-random cascade nodes. Reported but never
              used for flips - see the note in model/engine.py. Roughly half of
              these states begin with the NADase already running, so occupancy
              sits near 0.5-0.6 even for an UNINFECTED cell. That is an artefact
              of sampling, not a property of the system, and an earlier draft of
              this script wrongly used it as the flip basis.

Note on decision D6. Checkpoint 1 fixed f = 0.5 but did not name the ensemble.
It is fixed here, before the perturbation scan runs, as the `resting` ensemble.
Occupancy on that ensemble turns out to be 0 or 1 in every environment, so the
criterion reduces in practice to a deterministic change of outcome. That is
reported as a finding rather than hidden: given this wiring, the fate of an
infected cell is decided by the environment, not by the asynchronous update
order.

Writes: results/attractor_occupancy.csv
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R, engine as E          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)

# ---- fixed and recorded, per the reproducibility requirement --------------
SEED = 20261207
N_TRAJECTORIES = 2000
MAX_STEPS = 4000
FLIP_THRESHOLD_F = 0.5          # Checkpoint 1 decision D6


def occupancy_for(env, arch, forced=None, rng=None):
    """Returns dict of class -> fraction for both ensembles, plus diagnostics."""
    rng = rng or np.random.default_rng(SEED)
    nxt, change = R.next_state_table(env, arch, forced)
    atts = E.async_attractors(change)
    classes = [R.classify_attractor(a) for a in atts]
    amap = E.attractor_id_map(atts)

    out, unabs = {}, 0

    # --- resting ensemble: the flip basis --------------------------------
    # Repeated so that any order-dependence would show up as a fraction
    # strictly between 0 and 1 rather than being masked by a single run.
    resting = np.repeat(E.resting_state(), N_TRAJECTORIES)
    c, u = E.stochastic_occupancy(change, amap, resting, rng, MAX_STEPS)
    f = E.class_fractions(c, classes)
    unabs += u
    out["abort_resting"] = f.get("abort_succeeds", 0.0)
    out["phage_resting"] = f.get("phage_replicates", 0.0)
    out["stalled_resting"] = f.get("no_infection_or_stalled", 0.0)

    # --- metabolic-variation ensemble: robustness check -------------------
    init = E.metabolic_variation_states(rng, N_TRAJECTORIES)
    c, u = E.stochastic_occupancy(change, amap, init, rng, MAX_STEPS)
    f = E.class_fractions(c, classes)
    unabs += u
    out["abort_metabolic"] = f.get("abort_succeeds", 0.0)
    out["phage_metabolic"] = f.get("phage_replicates", 0.0)

    # --- mixed-cascade ensemble: DIAGNOSTIC, never a flip basis -----------
    init = E.mixed_cascade_states(rng, N_TRAJECTORIES)
    c, u = E.stochastic_occupancy(change, amap, init, rng, MAX_STEPS)
    f = E.class_fractions(c, classes)
    unabs += u
    out["abort_mixed_DIAGNOSTIC"] = f.get("abort_succeeds", 0.0)

    out["unabsorbed"] = unabs
    out["n_attractors"] = len(atts)
    return out


def main():
    rows = []
    for arch in R.ARCHITECTURES:
        for env in R.all_environments():
            rng = np.random.default_rng(SEED + env.code)
            occ = occupancy_for(env, arch, None, rng)
            rows.append(dict(
                architecture=arch,
                env_code=env.code,
                env_label=env.label(),
                infection=int(env.phage_infection),
                recognised=int((env.capsid_epitope_B1 or env.capsid_epitope_B2)),
                counter_arms="|".join(env.counter_arms()) or "none",
                n_counter_arms=len(env.counter_arms()),
                seed=SEED + env.code,
                n_trajectories=N_TRAJECTORIES,
                **occ,
            ))

    df = pd.DataFrame(rows)
    df["defended_resting"] = df.abort_resting >= FLIP_THRESHOLD_F
    df["defended_metabolic"] = df.abort_metabolic >= FLIP_THRESHOLD_F
    df["ensembles_agree"] = df.defended_resting == df.defended_metabolic
    df.to_csv(os.path.join(RESULTS, "attractor_occupancy.csv"), index=False, lineterminator="\n")

    print(f"seed base = {SEED}, trajectories per environment = {N_TRAJECTORIES}, "
          f"max steps = {MAX_STEPS}")
    print(f"flip threshold f = {FLIP_THRESHOLD_F}")
    print(f"unabsorbed trajectories (should be 0): {int(df.unabsorbed.sum())}\n")

    for arch in R.ARCHITECTURES:
        d = df[df.architecture == arch]
        inf = d[d.infection == 1]
        print(f"--- {arch} ---")
        print(f"  infected environments: {len(inf)}")
        print(f"    defence wins from a resting cell     : "
              f"{int(inf.defended_resting.sum())}/{len(inf)}")
        print(f"    defence wins on metabolic ensemble   : "
              f"{int(inf.defended_metabolic.sum())}/{len(inf)}")
        print(f"    ensembles disagree                   : "
              f"{int((~inf.ensembles_agree).sum())}")
        print("  abort occupancy (resting, the flip basis) by counter-arm set:")
        g = inf.groupby("counter_arms").abort_resting.agg(["mean", "size"])
        print(g.to_string().replace("\n", "\n    "))
        print()

    frac_rows = df[(df.abort_resting > 0) & (df.abort_resting < 1)]
    print(f"environments with NON-deterministic resting fate "
          f"(0 < occupancy < 1): {len(frac_rows)}")
    print("  (zero means the asynchronous update order never decides the "
          "outcome from a resting cell)\n")

    print("Environments where resting and metabolic ensembles disagree:")
    dd = df[(~df.ensembles_agree)]
    if len(dd):
        print(dd[["architecture", "env_label", "abort_resting",
                  "abort_metabolic"]].to_string(index=False))
    else:
        print("  none")


if __name__ == "__main__":
    main()
