#!/usr/bin/env python3
"""
Phase 3 - validation against published experimental observations.

Every `model_predicted_outcome` in validation.csv is COMPUTED from the model
here, not typed in by hand. That matters: a hand-written prediction column is
indistinguishable from a wish.

INTEGRITY RULE (the most important instruction in the handoff prompt):
if the model fails a validation row, the rules are NOT adjusted until the team
has seen the mismatch. This script only reports. It never writes to
model/rules.py, and nothing downstream of it tunes anything.

Writes: results/validation.csv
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

RESTING = int(R.pack(NAD_sufficient=True))


def env_code(**kw):
    c = 0
    for i, n in enumerate(R.INPUTS):
        if kw.get(n, False):
            c |= (1 << i)
    return R.Env(c)


def predict(env, arch, forced=None):
    """Exact outcome and final NAD+ level from a resting cell."""
    _, change = R.next_state_table(env, arch, forced)
    classes, deterministic, _ = E.fate_from(change, RESTING)
    reach = E.forward_reachable(change, RESTING)
    fps = np.flatnonzero((change == 0) & reach)
    nad = sorted({R.nad_level_name((int(s) >> R.IDX["NAD_sufficient"]) & 1,
                                   (int(s) >> R.IDX["NAD_depleted"]) & 1,
                                   (int(s) >> R.IDX["NAD_past_no_return"]) & 1)
                  for s in fps})
    outcome = "/".join(sorted(classes)) if classes else "none"
    return outcome, "/".join(nad), deterministic


def fmt(env, forced):
    bits = [n for n in R.INPUTS if getattr(env, n)] or ["no inputs"]
    f = ("; forced " + ", ".join(f"{k}={'ON' if v else 'OFF'}"
                                 for k, v in forced.items())) if forced else ""
    return "inputs: " + "+".join(bits) + f


# --------------------------------------------------------------------------
# The validation set
# --------------------------------------------------------------------------
# Each entry: (observation, source, read_in_full, organism, env, forced,
#              observed_outcome, architectures_this_row_applies_to)

DEFENDED = dict(phage_infection=True, capsid_epitope_B1=True)

ROWS = [
    dict(
        observation="Thoeris-carrying cells deplete NAD+ after phage infection",
        source="10.1101/2021.01.06.425286",
        read="yes (bioRxiv preprint; Nature version not read)",
        organism="B. cereus MSX-D12 Thoeris in B. subtilis BEST7003, phage SPO1",
        env=env_code(**DEFENDED), forced=None,
        observed="NAD+ completely depleted by 60 min post-infection (MOI 5); "
                 "culture collapse at 70-80 min",
        expect_outcome="abort_succeeds", expect_nad="L3_past_no_return",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Cells LACKING Thoeris do not deplete NAD+ on infection",
        source="10.1101/2021.01.06.425286",
        read="yes (bioRxiv preprint; Nature version not read)",
        organism="B. subtilis BEST7003 without Thoeris, phage SPO1",
        env=env_code(**DEFENDED), forced={"ThsA_NADase_active": 0},
        observed="no NAD+ depletion; phage lyses the culture (~120 min)",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Uninfected Thoeris-carrying cells do not deplete NAD+",
        source="10.1101/2021.01.06.425286",
        read="yes (bioRxiv preprint; Nature version not read)",
        organism="B. cereus MSX-D12 Thoeris in B. subtilis BEST7003, uninfected",
        env=env_code(), forced=None,
        observed="no NAD+ depletion",
        expect_outcome="no_infection_or_stalled", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="ThsA NADase catalytic mutant abolishes BOTH defence and "
                    "NAD+ depletion",
        source="10.1101/2021.01.06.425286",
        read="yes (bioRxiv preprint; Nature version not read)",
        organism="B. cereus MSX-D12 ThsA N112A in B. subtilis BEST7003",
        env=env_code(**DEFENDED), forced={"ThsA_NADase_active": 0},
        observed="defence abolished and NAD+ depletion abrogated",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="ThsA filament assembly is REQUIRED for NADase activity "
                    "and for defence",
        source="10.1038/s41586-024-07092-x",
        read="yes (author-hosted PDF)",
        organism="B. cereus MSX-D12 ThsA helical-interface mutants, B. subtilis",
        env=env_code(**DEFENDED), forced={"ThsA_filament": 0},
        observed="interface mutants impaired oligomerisation and NADase "
                 "activation and abolished defence in cells",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Sponge proteins that sequester the signal inhibit Type I "
                    "Thoeris",
        source="10.1038/s41586-022-05375-9",
        read="yes (author-hosted PDF)",
        organism="B. cereus MSX-D12 Thoeris in B. subtilis BEST7003",
        env=env_code(signal_sponge=True, **DEFENDED), forced=None,
        observed="signal absent from lysates when sponge co-expressed; "
                 "Thoeris defence overcome",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Phage proteins binding the ThsB sensor block signal "
                    "production and defeat defence",
        source="10.1016/j.cell.2024.12.035",
        read="yes (author-hosted PDF)",
        organism="B. cereus MSX-D12 Thoeris in B. subtilis BEST7003, SBSphiJ",
        env=env_code(tad_sensor_blocker=True, **DEFENDED), forced=None,
        observed="tad3 knocked into SBSphiJ made the phage fully resistant "
                 "to Thoeris",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Signal-cleaving glycosidase inactivates Type I Thoeris "
                    "defence",
        source="10.64898/2026.05.28.727677",
        read="yes (PMC)",
        organism="mycobacteriophage RyDEP vs B. cereus MSX-D12 Type I Thoeris",
        env=env_code(signal_glycosidase=True, **DEFENDED), forced=None,
        observed="RyDEP enabled phage evasion of Type I Thoeris in plaque "
                 "assays; catalytic mutant lost the phenotype",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Small-molecule ThsA inhibitors restore phage replication "
                    "by preventing signal-activated filamentation",
        source="10.64898/2026.04.28.721336",
        read="yes (PMC; preprint, not peer reviewed)",
        organism="B. cereus MSX-D12 Type I Thoeris in B. subtilis RM125, SPO1",
        env=env_code(**DEFENDED), forced={"ThsA_filament": 0},
        observed="CB-1, CB-6 and NCI-2 restored SPO1 plaquing ~10^4-fold, to "
                 "the level seen on non-defended hosts",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="Designed protein binders of ThsA overcome Type I Thoeris, "
                    "restoring plating efficiency toward the undefended control",
        source="10.1038/s41467-026-74301-8",
        read="yes (PMC full text, re-opened 14 Dec 2026)",
        organism="B. subtilis Type I Thoeris, phage SBSphiJ",
        env=env_code(**DEFENDED), forced={"ThsA_filament": 0},
        observed="Thoeris reduces SBSphiJ plating efficiency by 5 orders of "
                 "magnitude; 2 of 5 designed binders abolished defence, "
                 "restoring plating to ~control",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
]

# --- the combinatorial sensor dataset -------------------------------------
# Ofir 2021, B. dafuensis FJAT-25496: ThsA+TIR1, ThsA+TIR2 and ThsA+TIR1+TIR2
# against four phages with a crossed specificity pattern. This is the dataset
# the handoff prompt said had not been confirmed to exist. It DOES, and it is
# the one target that directly tests the combinatorial sensor layer.
COMBI_OFIR = []
for construct, forced in (("ThsA+TIR1 only", {"ThsB2_active": 0}),
                          ("ThsA+TIR2 only", {"ThsB1_active": 0}),
                          ("ThsA+TIR1+TIR2", None)):
    for phage, ep in (("phage recognised by TIR1", dict(capsid_epitope_B1=True)),
                      ("phage recognised by TIR2", dict(capsid_epitope_B2=True))):
        protected = (
            (construct == "ThsA+TIR1 only" and "TIR1" in phage) or
            (construct == "ThsA+TIR2 only" and "TIR2" in phage) or
            (construct == "ThsA+TIR1+TIR2"))
        COMBI_OFIR.append(dict(
            observation=f"COMBINATORIAL SENSOR: {construct} vs {phage}",
            source="10.1101/2021.01.06.425286",
            read="yes (bioRxiv preprint; Nature version not read)",
            organism="B. dafuensis FJAT-25496 two-TIR Thoeris locus in "
                     "B. subtilis BEST7003",
            env=env_code(phage_infection=True, **ep), forced=forced,
            observed=("protected" if protected else "NOT protected"),
            expect_outcome=("abort_succeeds" if protected else "phage_replicates"),
            expect_nad=("L3_past_no_return" if protected else "L0_sufficient"),
            archs=R.ARCHITECTURES,
        ))

# --- Roberts 2025 combinatorial operon data -------------------------------
COMBI_ROBERTS = [
    dict(
        observation="COMBINATORIAL SENSOR: thsB1+thsB2 without thsA gives no "
                    "defence and no NAD depletion",
        source="10.1038/s41564-025-02150-0",
        read="yes (PMC)",
        organism="S. aureus 08BA02176 Sau-Thoeris in RN4220",
        env=env_code(**DEFENDED), forced={"ThsA_NADase_active": 0},
        observed="NOT protected; no NAD(H) depletion",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
    dict(
        observation="COMBINATORIAL SENSOR: in Sau-Thoeris neither ThsB paralog "
                    "alone supports defence (ThsB2 disabled)",
        source="10.1038/s41564-025-02150-0",
        read="yes (PMC)",
        organism="S. aureus 08BA02176 Sau-Thoeris, ThsB2 E81Q / F6A",
        env=env_code(**DEFENDED), forced={"ThsB2_active": 0},
        observed="NOT protected - immunity to Phi80alpha-vir disrupted",
        expect_outcome="phage_replicates", expect_nad="L0_sufficient",
        archs=R.ARCHITECTURES,
    ),
]

ALL_ROWS = ROWS + COMBI_OFIR + COMBI_ROBERTS


def main():
    out = []
    for arch in R.ARCHITECTURES:
        for r in ALL_ROWS:
            if arch not in r["archs"]:
                continue
            outcome, nad, det = predict(r["env"], arch, r["forced"])
            pred = f"{outcome} (NAD {nad})"
            exp = f"{r['expect_outcome']} (NAD {r['expect_nad']})"
            verdict = "match" if (outcome == r["expect_outcome"]
                                  and nad == r["expect_nad"]) else "MISMATCH"
            out.append(dict(
                architecture=arch,
                observation=r["observation"],
                source=r["source"],
                source_read_in_full=r["read"],
                organism_and_system=r["organism"],
                model_input_setting=fmt(r["env"], r["forced"]),
                model_predicted_outcome=pred,
                observed_outcome=r["observed"],
                expected_model_outcome=exp,
                deterministic=det,
                verdict=verdict,
            ))

    # Two aspects the model cannot be asked about at all. Recorded as
    # untestable rather than quietly dropped.
    for arch in R.ARCHITECTURES:
        out.append(dict(
            architecture=arch,
            observation="ThsA activation is switch-like / highly cooperative in "
                        "the signal concentration (~100-fold activity rise over "
                        "one order of magnitude of gcADPR)",
            source="10.1038/s41586-024-07092-x",
            source_read_in_full="yes (author-hosted PDF)",
            organism_and_system="B. cereus MSX-D12 ThsA, in vitro",
            model_input_setting="n/a - requires a dose-response",
            model_predicted_outcome="n/a",
            observed_outcome="switch-like, highly cooperative response",
            expected_model_outcome="n/a",
            deterministic=True,
            verdict="untestable",
        ))
        out.append(dict(
            architecture=arch,
            observation="Signal-cleaving glycosidase additionally REGENERATES "
                        "NAD+ after the effector has fired",
            source="10.64898/2026.05.28.727677",
            source_read_in_full="yes (PMC)",
            organism_and_system="in vitro, purified salvage enzymes",
            model_input_setting="n/a - arm excluded as UNSUPPORTED (U1)",
            model_predicted_outcome="n/a",
            observed_outcome="ADP-ribose converted to NAD+ IN VITRO only; no "
                             "cellular NAD+ measurement, no post-effector test",
            expected_model_outcome="n/a",
            deterministic=True,
            verdict="untestable",
        ))

    df = pd.DataFrame(out)
    df.to_csv(os.path.join(RESULTS, "validation.csv"), index=False, lineterminator="\n")

    print(f"validation rows: {len(df)}\n")
    for arch in R.ARCHITECTURES:
        d = df[df.architecture == arch]
        v = d.verdict.value_counts()
        print(f"--- {arch} ---")
        print(f"  match     : {int(v.get('match', 0))}")
        print(f"  MISMATCH  : {int(v.get('MISMATCH', 0))}")
        print(f"  untestable: {int(v.get('untestable', 0))}")
        mm = d[d.verdict == "MISMATCH"]
        if len(mm):
            print("  mismatched rows:")
            for _, r in mm.iterrows():
                print(f"    - {r.observation}")
                print(f"        predicted: {r.model_predicted_outcome}")
                print(f"        observed : {r.observed_outcome}")
        print()


if __name__ == "__main__":
    main()
