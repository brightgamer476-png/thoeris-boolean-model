#!/usr/bin/env python3
"""
Exhaustive synchronous and asynchronous attractors for every environment and
both sensor architectures.

Exact, not sampled: all 8192 internal states are enumerated for each of the
64 environments x 2 architectures.

Writes:
  results/attractors.csv          one row per attractor
  results/attractor_summary.csv   one row per (architecture, environment)
  results/scheme_disagreements.csv  where synchronous and asynchronous differ

The asynchronous results are the ones to lead with: synchronous updating
assumes every protein changes state in lockstep, which no cell does, and its
spurious cycles are a known artefact of that assumption.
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


def state_to_str(s):
    return "".join(str((s >> R.IDX[n]) & 1) for n in R.INTERNAL)


def active_nodes(s):
    return "|".join(n for n in R.INTERNAL if (s >> R.IDX[n]) & 1) or "(none)"


def main():
    att_rows, sum_rows, disagree_rows = [], [], []

    for arch in R.ARCHITECTURES:
        for env in R.all_environments():
            res = E.analyse(env, arch)

            for scheme, atts, classes in (
                ("synchronous", res["sync_attractors"], res["sync_classes"]),
                ("asynchronous", res["async_attractors"], res["async_classes"]),
            ):
                basins = (res["sync_basins"] if scheme == "synchronous"
                          else [b.sum() for b in
                                E.attractor_basins_async(res["change_mask"], atts)])
                for aid, (att, cls) in enumerate(zip(atts, classes)):
                    rep = att[0]
                    att_rows.append(dict(
                        architecture=arch,
                        env_code=env.code,
                        env_label=env.label(),
                        counter_arms="|".join(env.counter_arms()) or "none",
                        scheme=scheme,
                        attractor_id=aid,
                        attractor_type=("fixed_point" if len(att) == 1 else "cycle"),
                        size=len(att),
                        biological_class=cls,
                        basin_size=int(basins[aid]),
                        representative_state=state_to_str(rep),
                        active_nodes=active_nodes(rep),
                        nad_level=R.nad_level_name(
                            (rep >> R.IDX["NAD_sufficient"]) & 1,
                            (rep >> R.IDX["NAD_depleted"]) & 1,
                            (rep >> R.IDX["NAD_past_no_return"]) & 1),
                    ))

            s_cls = sorted(set(res["sync_classes"]))
            a_cls = sorted(set(res["async_classes"]))
            n_cyc_s = sum(1 for a in res["sync_attractors"] if len(a) > 1)
            n_cyc_a = sum(1 for a in res["async_attractors"] if len(a) > 1)

            sum_rows.append(dict(
                architecture=arch,
                env_code=env.code,
                env_label=env.label(),
                infection=int(env.phage_infection),
                counter_arms="|".join(env.counter_arms()) or "none",
                n_attractors_sync=len(res["sync_attractors"]),
                n_attractors_async=len(res["async_attractors"]),
                n_cyclic_sync=n_cyc_s,
                n_cyclic_async=n_cyc_a,
                classes_sync="|".join(s_cls),
                classes_async="|".join(a_cls),
                schemes_agree=(s_cls == a_cls),
                multistable_async=(len(res["async_attractors"]) > 1),
            ))

            if s_cls != a_cls:
                disagree_rows.append(dict(
                    architecture=arch, env_code=env.code, env_label=env.label(),
                    classes_sync="|".join(s_cls), classes_async="|".join(a_cls),
                    n_cyclic_sync=n_cyc_s, n_cyclic_async=n_cyc_a,
                ))

    att = pd.DataFrame(att_rows)
    summary = pd.DataFrame(sum_rows)
    dis = pd.DataFrame(disagree_rows)

    att.to_csv(os.path.join(RESULTS, "attractors.csv"), index=False, lineterminator="\n")
    summary.to_csv(os.path.join(RESULTS, "attractor_summary.csv"), index=False, lineterminator="\n")
    dis.to_csv(os.path.join(RESULTS, "scheme_disagreements.csv"), index=False, lineterminator="\n")

    # ---- report ----------------------------------------------------------
    print(f"environments: {len(R.all_environments())}  architectures: {len(R.ARCHITECTURES)}")
    print(f"attractor rows written: {len(att)}\n")

    for arch in R.ARCHITECTURES:
        sa = summary[summary.architecture == arch]
        print(f"--- {arch} ---")
        print(f"  environments with a cyclic attractor (async): "
              f"{int((sa.n_cyclic_async > 0).sum())}")
        print(f"  environments with a cyclic attractor (sync) : "
              f"{int((sa.n_cyclic_sync > 0).sum())}")
        print(f"  multistable environments (async)            : "
              f"{int(sa.multistable_async.sum())}")
        print(f"  sync/async class disagreements              : "
              f"{int((~sa.schemes_agree).sum())}")
        print("  async outcome classes across environments:")
        print(sa.classes_async.value_counts().to_string().replace("\n", "\n    "))
        print()

    if len(dis):
        print("SCHEME DISAGREEMENTS (first 10):")
        print(dis.head(10).to_string(index=False))
    else:
        print("No synchronous/asynchronous disagreement in outcome classes.")

    cyc = att[(att.attractor_type == "cycle")]
    if len(cyc):
        print(f"\nCYCLIC ATTRACTORS FOUND: {len(cyc)} "
              f"(characterised in attractors.csv, not discarded)")
        print(cyc[["architecture", "env_label", "scheme", "size",
                   "biological_class"]].head(12).to_string(index=False))


if __name__ == "__main__":
    main()
