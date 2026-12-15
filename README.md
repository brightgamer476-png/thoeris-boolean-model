# Type I Thoeris — single-cell Boolean model

**Repository:** <https://github.com/brightgamer476-png/thoeris-boolean-model>
· **Showcase:** <https://claude.ai/artifact/5ZvDGKFvSBGUVnhsPDhxmJ>
· **Explorer:** <https://claude.ai/artifact/2vbQSfXUt4smC4FiAVuL2t>

A logical (Boolean) model of the single-cell decision made by the **Type I
Thoeris** anti-phage defence system: whether an infected cell commits to
abortive infection through NAD⁺ depletion, or fails and lets the phage
replicate.

The method — Boolean network modelling with attractor and perturbation
analysis — is over twenty years old and is reused here deliberately. **The
novelty is the system, not the method.** Established framework, unmodelled
system. Nothing in this repository is a methodological advance.

Scope is **Type I only** (ThsA = SIR2 + SLOG, signalling through 1″–3′ gcADPR,
killing through NAD⁺ depletion). No Type II, III or IV finding enters the
model; near-misses that were excluded are listed in
`phase1/curation_notes.md` §3.

---

## Running it

```bash
pip install -r requirements.txt

python model/rules.py          # self-checks; exits non-zero on failure
python src/01_attractors.py    # exhaustive sync + async attractors
python src/02_stochastic.py    # attractor occupancy
python src/03_perturbations.py # single + double perturbation scan (~2 min)
python src/04_figures.py       # working figures used during analysis
python src/05_export_sbml.py   # SBML-qual, one file per architecture
python src/06_validation.py    # Phase 3 validation table

python src/07_figures_publication.py   # manuscript figures -> results/figures/
python src/08_codegen_js.py            # generate the app's rules from rules.py
python src/09_verify_js_rules.py       # MUST print PASS - gates the app build
python src/10_app_data.py              # precomputed data for the app
```

`07_figures_publication.py` is additive: it does not replace `04_figures.py`,
which still produces the working figures. It writes the four manuscript figures
to `results/figures/` as vector PDF (for submission) plus 300 dpi PNG, with
fonts embedded as Type 42. Its palette was checked against a colour-vision
validator before any plotting code was written; the two palettes that failed
are recorded in the script's docstring so they are not re-proposed.

Each script is runnable on its own and writes into `results/`. Every random
seed is fixed in source (`SEED = 20261207`); a clean checkout reproduces
identical output. Nothing is sampled where it could be enumerated.

---

## Layout

```
model/rules.py       node list + update rules — THE SINGLE SOURCE OF TRUTH
model/engine.py      attractor machinery (no biology, no rules)
src/01..06           analysis scripts, each writing to results/
src/07               publication figures, writing to results/figures/
src/08..10           web-app codegen, its verification test, and its data
phase1/              Checkpoint 1 deliverables: nodes.csv, edges.csv,
                     curation_notes.md
phase4/              Phase 4 records: novelty search, Garb re-read,
                     scope justification, Checkpoint 3
manuscript/          Methods and Results drafts; Intro/Discussion outlines
talk/                presentation timing plan and demo script
app/                 the interactive explorer (static, deployable)
results/             all generated output
results/figures/     the four manuscript figures (PDF + PNG)
```

### The app's rules are generated, not written

`app/rules.generated.js` is emitted from `model/rules.py` by
`src/08_codegen_js.py`, and `src/09_verify_js_rules.py` checks the generated
JavaScript against the Python model over all 1,048,576 state transitions
(2 architectures × 64 environments × 8,192 states), exiting non-zero on any
mismatch. The browser and the paper therefore cannot disagree. Do not hand-edit
that file; change `model/rules.py` and regenerate.

`model/engine.py` is a helper module the prompt's layout does not name. It
holds only graph and state-space computation so that `rules.py` stays purely
the biology, and so no script can define a rule of its own.

---

## The model

**19 nodes.** 6 free inputs, 13 internal.

| layer | nodes |
|---|---|
| input | `phage_infection`, `capsid_epitope_B1`, `capsid_epitope_B2`, `tad_sensor_blocker`, `signal_sponge`, `signal_glycosidase` |
| sensor | `ThsB1_active`, `ThsB2_active` |
| signal | `signal_synthesised`, `signal_available`, `signal_above_threshold` |
| effector | `ThsA_SLOG_occupied`, `ThsA_filament`, `ThsA_NADase_active` |
| metabolic | `NAD_sufficient`, `NAD_depleted`, `NAD_past_no_return` |
| output | `abort_succeeds`, `phage_replicates` |

2⁶ = **64 environments** (one phage genotype against one host), 2¹³ = **8,192
internal states** each, 524,288 states in total. Attractors are computed
exactly and exhaustively; nothing is sampled.

### The four design commitments

**(a) Counter-arms intercept at distinct points.** Three phage arms, not four,
and at two distinct points rather than one — see "Departures" below.

**(b) NAD⁺ is multi-level.** Three Boolean nodes encode **four** ordered
states, written as one monotone ladder in `nad_next_level()` rather than three
independent bit rules:

```
(suff, depl, pnr)
 (1,0,0)  L0  sufficient
 (0,0,0)  L1  declining
 (0,1,0)  L2  depleted      (still recoverable)
 (0,1,1)  L3  past no return  — LATCHED, absorbing
```

The constraint `pnr → depl → ¬suff` holds for every successor of every state,
including states that violate it, which drain into the legal subspace in one
step. `model/rules.py` asserts this exhaustively.

**(c) The activation threshold is its own node** so the perturbation scan can
move it: forcing `signal_above_threshold` ON lowers the threshold, forcing it
OFF raises it.

**(d) The sensor layer is combinatorial** — and is built **two ways**, because
the literature does not settle it (Checkpoint 1 decision D1):

- `parallel_OR` — two paralogs, independent specificities, shared signal pool.
- `hierarchical_AND` — paralog 1 recognises capsid and recruits paralog 2,
  which supplies cyclase activity; neither alone suffices, and paralog 2 has
  no specificity of its own, so `capsid_epitope_B2` is inert.

Every result is reported for both. Neither is presented as the biology.

### Encoding notes

- `phage_infection` gates **both** sensors. The capsid-epitope inputs describe
  a property of the infecting phage and are vacuous without infection;
  `edges.csv` lists edge E01 against `ThsB1_active` only.
- Only the **13 internal nodes** are perturbed. Forcing an input is identical
  to moving to another environment, and all 64 are already enumerated.
- `SYMBOLIC_RULES` is a declarative mirror of the executable rules, used for
  the SBML export and for human audit. `verify_symbolic_rules()` checks the
  two against each other over all 8,192 states × 64 environments × both
  architectures, so they cannot silently diverge.

---

## Departures from the handoff prompt

All six are argued in full in `phase1/curation_notes.md` §5.

1. **Counter-arm 4 (post-effector NAD⁺ rescue) was dropped** as UNSUPPORTED.
   The cited work shows ADP-ribose converted to NAD⁺ *in vitro* with purified
   salvage enzymes; there is no cellular NAD⁺ measurement and no test after the
   effector has fired. 7 inputs → 6; 128 environments → 64.
2. **Counter-arm 1 was split.** Tad3–Tad7 bind the sensor; only Tad8 binds an
   effector and Tad8 is **Type II**, which the prompt's own hard constraint
   excludes. Effector-directed interception exists only as engineered or
   chemical intervention, so it is a **perturbation**, not an environment input.
3. **Sensor architecture is built both ways** rather than assuming one.
4. **The combinatorial sensor dataset exists** and is the primary Phase 3
   target.
5. Two "likely paywalled" sources were read in full.
6. The novelty-positioning reference does not support the claim made of it.

---

## Honest limitations

State these rather than letting a reviewer find them.

- **The Boolean abstraction captures logic, not kinetics.** No dose–response,
  no titration, no rate. The measured cooperativity of ThsA activation is
  evidence for the threshold node's existence, not something the model
  reproduces.
- **Sponge and glycosidase are topologically identical in the model.** Both
  inhibit `signal_available`, so **no perturbation separates them** and the
  model predicts no differential rescue between the two. The literature
  distinguishes them by cADPR isomer preference, which is quantitative and
  outside Boolean scope. The three-way counter-arm asymmetry is really
  **two-way**.
- **The attractor landscape is shallow** — two fates, no rich differentiation
  tree. More than that: because `NAD_past_no_return` is absorbing,
  `abort_succeeds` is a reachable attractor in almost every environment,
  including uninfected ones. The attractor *inventory* therefore barely
  discriminates; the basins and occupancy do.
- **From a resting cell the outcome is fully deterministic** — occupancy is 0
  or 1 in every environment, so the asynchronous update order never decides
  the fate. The race is in the interception geometry, not in timing. A model
  that resolved *when* a counter-arm arrives relative to sensor firing would
  be a different and more demanding model.
- **Counter-arms are present from t=0.** Late interception, after the sensor
  has already fired, is not represented.
- **Population-level cooperativity is out of scope and matters here**:
  chemically inhibiting the immune system of only ~10% of a bacterial
  population was sufficient for phage to lyse the entire population, because
  abortive infection protects only as "herd immunity"
  (`10.64898/2026.04.28.721336`; preprint). A single-cell model cannot
  represent that, so a cell-level rescue result does not translate directly
  into a population-level one. Note that the demonstration used a mixture of
  two *B. subtilis* strains carrying a Type I and a Type II Thoeris system
  respectively, so it is a result about abortive infection generally rather
  than a pure Type I result.
- **E16 is the weakest edge in the model** and it is the one that creates
  irreversibility. No study demonstrates a discrete point of no return or
  measures recovery from partial depletion.
- **The field is moving fast.** Four of the sources are 2026 preprints. This
  is a snapshot of current evidence, not a settled account.

---

## Reproducibility

- `SEED = 20261207`, fixed in `src/02_stochastic.py` and
  `src/03_perturbations.py`; per-environment seeds are `SEED + env_code` and
  are written into `attractor_occupancy.csv`.
- Trajectory count: 2,000 per environment, recorded in the output.
- Attractors, basins and all perturbation outcomes are computed **exactly**;
  simulation is invoked only where more than one outcome class is reachable
  from the initial state, which under the resting ensemble never happens.
