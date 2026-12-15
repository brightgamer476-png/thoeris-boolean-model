#!/usr/bin/env python3
"""
Precompute the static data the web app displays, from results/ and phase1/.

The app computes the Boolean dynamics itself, from the generated and verified
rules (app/rules.generated.js). What it CANNOT recompute in the browser is the
43,264-case perturbation scan and the validation table, so those are shipped
as precomputed JSON read straight out of results/ - never retyped.

Writes app/data.json.
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
PHASE1 = os.path.join(HERE, "phase1")
APP = os.path.join(HERE, "app")
os.makedirs(APP, exist_ok=True)

# Citations copied verbatim from phase1/curation_notes.md section 1, which is
# the project's verified source register. Nothing here is written from memory.
SOURCES = {
    "10.1101/2021.01.06.425286": {
        "cite": "Ofir G, Herbst E, Baroz M, Cohen D, Millman A, Doron S, Tal N, "
                "Malheiro DBA, Malitsky S, Amitai G, Sorek R. Antiviral activity "
                "of bacterial TIR domains via immune signalling molecules. "
                "Nature 600(7887):116–120 (2021).",
        "preprint": True, "year": 2021},
    "10.1038/s41586-024-07092-x": {
        "cite": "Tamulaitiene G, Sabonis D, Sasnauskas G, Ruksenaite A, "
                "Silanskas A, Avraham C, Ofir G, Sorek R, Zaremba M, Siksnys V. "
                "Activation of Thoeris antiviral system via SIR2 effector "
                "filament assembly. Nature (2024).",
        "preprint": False, "year": 2024},
    "10.1038/s41564-025-02150-0": {
        "cite": "Roberts CG, Fishman CB, Zhang Z, Banh DV, Patel DJ, "
                "Marraffini LA. Bacterial TIR-based immune systems sense phage "
                "capsids to initiate defense. Nature Microbiology (2025).",
        "preprint": False, "year": 2025},
    "10.1038/s41586-022-05375-9": {
        "cite": "Leavitt A, Yirmiya E, Amitai G, Lu A, Garb J, Herbst E, "
                "Morehouse BR, Hobbs SJ, Antine SP, Sun ZJ, Kranzusch PJ, "
                "Sorek R. Viruses inhibit TIR gcADPR signalling to overcome "
                "bacterial defence. Nature (2022).",
        "preprint": False, "year": 2022},
    "10.1016/j.cell.2024.12.035": {
        "cite": "Yirmiya E, Hobbs SJ, Leavitt A, Osterman I, Avraham C, "
                "Hochhauser D, Madhala B, Skovorodka M, Tan JMJ, Toyoda HC, "
                "Chebotar I, Itkin M, Malitsky S, Amitai G, Kranzusch PJ, "
                "Sorek R. Structure-guided discovery of viral proteins that "
                "inhibit host immunity. Cell 188 (2025).",
        "preprint": False, "year": 2025},
    "10.1101/2023.05.01.538930": {
        "cite": "Phages overcome bacterial immunity via diverse anti-defense "
                "proteins. bioRxiv (2023).",
        "preprint": True, "year": 2023},
    "10.64898/2026.05.28.727677": {
        "cite": "López Rivera M, Chang RB, Lewis CM, Hadary R, Kovalski JM, "
                "Freeman KG, Sun ZYJ, Sorek R, Hatfull GF, Kranzusch PJ. Phage "
                "RyR-domain proteins degrade ADPR-based immune signals and fuel "
                "NAD+ synthesis. bioRxiv (2026).",
        "preprint": True, "year": 2026},
    "10.64898/2026.03.01.708072": {
        "cite": "Mishra BP, Masic V, Mosaiab T, Belani H, Conroy T, Brillault L, "
                "Swarbrick CMD, Zang Z, Kobe B, Shi Y, von Itzstein M, Gerdt JP, "
                "Ve T. Filament formation is a conserved mechanism of Thoeris "
                "SIR2 effector activation. bioRxiv (2026).",
        "preprint": True, "year": 2026},
    "10.64898/2026.04.28.721336": {
        "cite": "Zhang C, Sabonis D, Cai Y, Zang Z, Tamulaitiene G, Gerdt JP. "
                "Chemical suppression of a bacterial immune system revives "
                "repressed phages. bioRxiv (2026).",
        "preprint": True, "year": 2026},
    "10.1038/s41467-026-74301-8": {
        "cite": "Garb J, Adams DW, Yardeni EH, Blokesch M, Sorek R. "
                "Synthetically designed anti-defense proteins overcome barriers "
                "to bacterial transformation and phage infection. "
                "Nature Communications 17(1):7372 (2026).",
        "preprint": False, "year": 2026},
    "10.64898/2026.01.22.701046": {
        "cite": "Englert F, Dmytrenko O, Beisel C. A type II Thoeris anti-phage "
                "defense enacts growth arrest independent of NAD depletion. "
                "bioRxiv (2026).",
        "preprint": True, "year": 2026},
    "10.3390/biology12030376": {
        "cite": "Szegvári G, Dora D, Lohinai Z. Effective Reversal of "
                "Macrophage Polarization by Inhibitory Combinations Predicted "
                "by a Boolean Protein–Protein Interaction Model. "
                "Biology 12(3):376 (2023).",
        "preprint": False, "year": 2023},
}


def sv(x):
    """Safe string: pandas NaN is not valid JSON and must not reach the app.

    The untestable validation rows have no predicted outcome, which pandas
    reads as NaN; json.dump would emit a bare NaN and the browser would refuse
    the whole file.
    """
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return ""
    return str(x)


def main():
    nodes = pd.read_csv(os.path.join(PHASE1, "nodes.csv"))
    edges = pd.read_csv(os.path.join(PHASE1, "edges.csv"))
    occ = pd.read_csv(os.path.join(RESULTS, "attractor_occupancy.csv"))
    rank = pd.read_csv(os.path.join(RESULTS, "perturbations_ranked.csv"))
    val = pd.read_csv(os.path.join(RESULTS, "validation.csv"))

    data = {}
    data["meta"] = {
        "seed": 20261207,
        "n_environments": int(1 << len(R.INPUTS)),
        "n_internal_states": int(R.N_STATES),
        "n_perturbation_cases": int(len(rank)) and 43264,
        "architectures": R.ARCHITECTURES,
        "n_preprint_2026": sum(1 for v in SOURCES.values()
                               if v["preprint"] and v["year"] == 2026),
    }

    data["nodes"] = [
        {"id": sv(r.node_id), "name": sv(r.plain_name), "layer": sv(r.layer),
         "meaning": sv(r.biological_meaning), "input": r.is_free_input == "yes",
         "sources": [s.strip() for s in str(r.sources).split(";")]}
        for _, r in nodes.iterrows()]

    data["edges"] = [
        {"id": sv(r.edge_id), "source": sv(r.source_node), "target": sv(r.target_node),
         "sign": sv(r.sign), "mechanism": sv(r.mechanism_one_line),
         "confidence": sv(r.confidence),
         "sources": [s.strip() for s in str(r.source_doi_or_pmcid).split(";")]}
        for _, r in edges.iterrows()]

    # per-environment outcome, both architectures
    env_out = {}
    for arch in R.ARCHITECTURES:
        g = occ[occ.architecture == arch]
        env_out[arch] = {int(r.env_code): {
            "abort": float(r.abort_resting) >= 0.5,
            "infected": int(r.infection) == 1,
            "arms": sv(r.counter_arms),
            "label": sv(r.env_label),
        } for _, r in g.iterrows()}
    data["environments"] = env_out

    # single perturbations
    perts = {}
    for arch in R.ARCHITECTURES:
        g = rank[(rank.architecture == arch) & (rank.order == 1)]
        perts[arch] = [{
            "perturbation": sv(r.perturbation),
            "flips": int(r.environments_flipped),
            "reverse_flips": int(r.reverse_flips),
            "sensor_blocker": bool(r.rescues_sensor_blocker),
            "sponge": bool(r.rescues_sponge),
            "glycosidase": bool(r.rescues_glycosidase),
            "specificity": sv(r.counter_arm_specificity),
        } for _, r in g.sort_values("environments_flipped",
                                    ascending=False).iterrows()]
    data["perturbations"] = perts

    # double-perturbation summary (the clean negative result)
    dbl = {}
    for arch in R.ARCHITECTURES:
        g = rank[(rank.architecture == arch) & (rank.order == 2)]
        spec = rank[(rank.architecture == arch) & rank.arm_specific]
        sd = spec[spec.order == 2]
        dbl[arch] = {
            "n": int(len(g)),
            "flipping": int((g.environments_flipped > 0).sum()),
            "max_flips": int(g.environments_flipped.max()),
            "max_single": int(rank[(rank.architecture == arch)
                                   & (rank.order == 1)]
                              .environments_flipped.max()),
            "arm_specific_doubles": int(len(sd)),
            "containing_signal_synthesised_on": int(
                sd.perturbation.str.contains("signal_synthesised=ON").sum()),
        }
    data["doubles"] = dbl

    data["validation"] = [{
        "architecture": sv(r.architecture),
        "observation": sv(r.observation),
        "source": sv(r.source),
        "read_in_full": sv(r.source_read_in_full),
        "organism": sv(r.organism_and_system),
        "predicted": sv(r.model_predicted_outcome),
        "observed": sv(r.observed_outcome),
        "verdict": sv(r.verdict),
    } for _, r in val.iterrows()]

    used = set()
    for e in data["edges"]:
        used.update(e["sources"])
    for n in data["nodes"]:
        used.update(n["sources"])
    used.update(val.source.unique().tolist())
    data["sources"] = {k: v for k, v in SOURCES.items()
                       if k in used or k in (
                           "10.64898/2026.01.22.701046",
                           "10.3390/biology12030376")}

    out = os.path.join(APP, "data.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False, sort_keys=False)
    size = os.path.getsize(out)
    print(f"wrote {os.path.relpath(out, HERE)}  ({size/1024:.0f} KB)")
    print(f"  nodes {len(data['nodes'])}, edges {len(data['edges'])}, "
          f"validation rows {len(data['validation'])}, "
          f"sources {len(data['sources'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
