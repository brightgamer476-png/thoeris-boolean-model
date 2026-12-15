# Type I Thoeris Boolean Model — Handoff Prompt, Phases 4–7

**For Claude Code. Read this whole file before doing anything.**

Phases 1–3 are complete: the network is curated, the model is built, validated
and reproducible. This document covers everything from there to four finished
outputs:

1. a submittable course deliverable
2. a manuscript for a specialist venue
3. a presentation
4. a deployed web app

You are continuing someone else's work, not starting fresh. The hardest
instruction in this file is also the simplest: **do not quietly improve things
that were decided deliberately.** Several results look like defects and are not.
They are listed below. If you think one of them is wrong, say so and stop —
do not fix it.

---

## 0. What already exists

Unzip `thoeris_boolean_model.zip`. You get:

```
model/rules.py       node list + update rules — THE SINGLE SOURCE OF TRUTH
model/engine.py      attractor machinery (no biology, no rules)
src/01..06           analysis scripts
phase1/nodes.csv     19 nodes
phase1/edges.csv     19 edges, each with source, organism, isomer, confidence
phase1/curation_notes.md   the curation record — READ THIS SECOND
results/             all generated output, including 4 figures and 2 SBML files
README.md            model description, encoding notes, limitations
requirements.txt     pinned versions
```

**First action, before any changes:** create a virtualenv, install
`requirements.txt`, and run all seven scripts in order:

```bash
python model/rules.py
python src/01_attractors.py
python src/02_stochastic.py
python src/03_perturbations.py   # ~2 min
python src/04_figures.py
python src/05_export_sbml.py
python src/06_validation.py
```

`model/rules.py` self-checks and exits non-zero on failure. Confirm the CSVs in
`results/` are byte-identical to the ones shipped. If they are not, stop and
report it — something about the environment differs and nothing downstream is
trustworthy until that is understood.

### The model in one paragraph

A single-cell Boolean model of whether a phage-infected bacterium commits to
abortive infection through NAD⁺ depletion, or fails and lets the phage
replicate. Infection engages one or more TIR sensors (ThsB) whose activation
depends on the capsid allele carried; activated sensors feed a shared gcADPR
signal pool; that pool must survive sequestration and enzymatic destruction and
cross a cooperative threshold before the ThsA effector binds ligand, polymerises
into its filament, and switches on its NADase; the NADase drives NAD⁺ through
four ordered states, the last of which is a latch, making the abort an
irreversible metabolic commitment. 19 nodes, 6 free inputs (64 environments),
13 internal nodes (8,192 states each). Attractors are computed exactly, never
sampled.

**The point of the model** is not that defence works. It is that the phage's
counter-measures intercept the cascade at *different points*, so which rescue
works depends on which counter-arm the phage carries.

---

## 1. Hard constraints

These carry over from Phases 1–3 and are not negotiable.

1. **Type I Thoeris only.** ThsA = SIR2 + SLOG, signalling through 1″–3′ gcADPR,
   killing through NAD⁺ depletion. A Type II, III or IV finding must never enter
   the model, the paper, the talk or the app. Near-misses that were already
   caught and excluded are in `curation_notes.md` §3 — re-read them so you do not
   re-import one.

2. **Never write a DOI, PMID, PMCID, author name, year, journal, volume or page
   from memory.** Every identifier must come from a page retrieved in the session
   where you write it, or be copied verbatim from `curation_notes.md` §1, which
   is a verified register. This applies to the paper, the slides and the app.

3. **Do not claim the method is novel.** Boolean network modelling with attractor
   and perturbation analysis is over twenty years old. The novelty is the
   *system*: an unmodelled one. Established framework, new target.

4. **Do not aim high-impact.** The realistic venue is a specialist
   systems-biology or microbiology outlet. Framing for anything above that will
   read as naive and will get the work desk-rejected.

5. **No population dynamics, no phage-therapy outcomes, no other defence
   systems.** Single-cell logic model. CBASS, toxin–antitoxin and "defensome"
   expansion are explicitly a later phase.

6. **If the model disagrees with an experiment, do not adjust the rules.** Record
   the mismatch, state predicted versus observed, give your best hypothesis, and
   stop and ask. Fitting the model to its own validation set is the single worst
   outcome available here.

---

## 2. Decisions already made — do not relitigate

| ID | Decision | Why |
|---|---|---|
| D1 | **Both sensor architectures are built and both are reported.** `parallel_OR` (two paralogs, independent specificities) and `hierarchical_AND` (paralog 1 recognises and recruits paralog 2; neither alone suffices). | The literature does not settle it; three organisms show three architectures. Reporting both turns a conflict into a result. |
| D2 | **The NAD⁺-regeneration counter-arm was dropped** as UNSUPPORTED. 6 inputs, not 7. 64 environments, not 128. | The cited work shows ADP-ribose → NAD⁺ *in vitro* with purified enzymes. No cellular measurement, no post-effector test. See `curation_notes.md` §2 U1. |
| D3 | **Effector-directed interception is a perturbation, not an environment input.** | The only Type I ThsA-binding inhibitors are engineered (designed binders) or chemical (small molecules), not phage-encoded. The one phage protein that binds a ThsA is Type II and is excluded by constraint 1. |
| D6 | **Flip criterion: abort occupancy from a resting cell crossing f = 0.5**, fixed before the scan ran. | Occupancy on that ensemble is 0 or 1 in every environment, so it reduces in practice to a deterministic change of outcome. That is reported, not hidden. |

---

## 3. Four known mismatches — these are a RESULT, not a bug

`results/validation.csv` contains four mismatches. **Do not fix them.**

- `parallel_OR`: 17 match, **1 mismatch** — predicts defence when *S. aureus*
  ThsB2 is disabled; the experiment observed none.
- `hierarchical_AND`: 15 match, **3 mismatches** — predicts no defence for three
  *B. dafuensis* combinatorial sensor cases where protection was observed.

Each architecture fails exactly the dataset that supports the other. That is the
model correctly showing that **the Type I sensor architecture is
organism-specific**, which is what the curation already recorded as conflict C1.

A hybrid sensor rule that satisfies both datasets at once would be fitting the
model to its own validation set. It was considered and rejected. Do not build it.

### The over-claim to avoid when writing this up

The model did **not** discover that sensor architectures differ — the Roberts
paper says so itself. What the model adds is the *functional consequence*: under
parallel wiring a second paralog provides backup against capsid escape; under
hierarchical wiring it does not, so a phage that escapes the first sensor escapes
entirely. Write that. "Our model reveals two architectures" is false and a
reviewer who knows the source will say so.

---

## 4. Phase 4 — close the three open items

Do this first. Two are integrity issues and one blocks the introduction.

### 4.1 The novelty claim has no source — BLOCKER

The project's positioning is: *existing logical models in phage–bacteria research
operate at the population level, leaving the single-cell intracellular niche
open.* The reference cited for this (Styles et al. 2021, Frontiers in
Microbiology 12:724767) **does not support it**:

- its "logical" category means **game-theoretic** models, not Boolean networks;
- one of its two logical examples is already intracellular (a single-bacterium
  host–pathogen game);
- it nowhere states that the single-cell niche is unexplored.

**Do not cite Styles 2021 for this claim.** Resolve it before writing a word of
the introduction, in this order:

1. Run a proper literature search for intracellular / single-cell Boolean or
   logical models of **bacterial** defence systems — anti-phage defence,
   restriction–modification, CRISPR, abortive infection, toxin–antitoxin. If a
   literature-search skill is available, use it rather than ad-hoc web search,
   and check every citation it returns.
2. If prior work exists, **the framing changes and you must say so** — better
   found now than in review. Reposition as "extends X to Thoeris" rather than
   "first".
3. If nothing exists, state it as an explicit absence-of-evidence claim in the
   project's own voice: *"we are not aware of a single-cell logical model of a
   bacterial abortive-infection decision; the logical models catalogued in
   [review] are game-theoretic."* Never as a bare "first".

Record what you searched and what you found. A null result that cannot be
reconstructed is not evidence.

### 4.2 Re-open Garb et al. 2026 full text

`10.1038/s41467-026-74301-8` (Nature Communications 17:7372, PMCID PMC13402655).
Open access, but PMC and the publisher both returned client errors during
curation. Two validation rows currently rest on publisher and PMC *page text*
rather than the article, and are flagged `source_read_in_full = NO` in
`validation.csv`. Retry; if it opens, confirm these two claims and update the
flag:

- Thoeris reduces SBSphiJ plating efficiency by five orders of magnitude;
- two of five designed binders abolished defence, restoring plating to roughly
  the undefended control; pull-downs show direct ThsA interaction.

If it still will not open, leave the flag as `NO` and say so in the paper's
methods. Do not quietly upgrade it.

### 4.3 Read reference 17

`10.64898/2026.01.22.701046` — "A type II Thoeris anti-phage defense system
enacts growth arrest independent of NAD depletion", bioRxiv 2026, free preprint.
This is the evidence that NAD⁺-depletion logic is **specific to Type I**, i.e.
the justification for the scope decision. The Methods needs that paragraph and
it currently has no read source behind it. Read it, then write the scope
justification citing it.

**→ CHECKPOINT 3.** Report what the novelty search found, whether Garb opened,
and the scope paragraph. If the novelty search found prior work, stop and discuss
the reframing before writing.

---

## 5. Phase 5 — the manuscript

Draft **Methods and Results in full.** For **Introduction and Discussion,
produce an annotated outline only** — section by section, with the evidence,
citations and figures slotted in, for the team to write prose from. Those two
sections need the authors' own framing and their supervisor's input.

### Structure

**Introduction** (outline only)
- Anti-phage defence and abortive infection as a cell-suicide strategy.
- Thoeris: sensor → diffusible signal → effector → NAD⁺ depletion. Type I scope,
  justified with §4.3.
- Phage counter-measures intercept at different points. This is the hook.
- The gap, stated per §4.1 — carefully, in the project's own voice.
- What this paper does.

**Methods** (full draft)
- Curation: what was included, what was excluded and why. Point at
  `curation_notes.md` as supplementary — it is unusually complete and is an asset.
- Node and edge definitions; the four design commitments.
- The NAD⁺ ladder, written out as the four ordered states.
- Both architectures, with the single rule that differs.
- Exhaustive synchronous and asynchronous attractor computation; why
  asynchronous leads.
- Stochastic ensembles and why the mixed-cascade one is diagnostic only.
- The flip criterion, f = 0.5, fixed in advance. State how it relates to the
  macrophage-repolarisation precedent (`10.3390/biology12030376`): same
  flip-relative-to-input-combination framing, but that paper uses a continuous
  polarisation index with a sign change under **synchronous** updating only,
  whereas this model has two discrete mutually exclusive outputs and leads with
  asynchronous plus stochastic analysis. The criterion is adapted, not inherited.
- Reproducibility: seed 20261207, pinned versions, byte-identical reruns.

**Results** (full draft)
1. The curated network: 19 nodes, 19 edges, three interception points.
2. Attractor structure — including the honest point that because
   `NAD_past_no_return` is absorbing, `abort_succeeds` is a reachable attractor
   in almost every environment, so the attractor *inventory* barely
   discriminates and the basins carry the signal.
3. Any single counter-arm defeats defence. 3/32 infected environments defended
   under parallel, 2/32 under hierarchical.
4. **The headline: rescue profile is set by interception point.**
   `signal_synthesised = ON` rescues sensor-blocker environments only (5 and 6
   environments). Everything at or below `signal_available` rescues all three
   arms (29 and 30). Pushing the sensors harder achieves almost nothing.
5. No double perturbation achieves specificity a single does not — all
   arm-specific pairs merely contain `signal_synthesised = ON`. A clean negative
   result; report it as one.
6. Validation, both architectures, including the four mismatches as §3 frames
   them.

**Discussion** (outline only)
- What the interception-point asymmetry means for designing anti-anti-phage
  interventions.
- Architecture-dependence and what would settle it experimentally.
- Limitations — the README list is already most of this section.
- The obvious next extension (§7.4 below).

### Limitations — state these, do not let a reviewer find them

- Boolean captures logic, not kinetics. The measured cooperativity of ThsA
  activation is evidence for the threshold node's existence, not something the
  model reproduces.
- **Sponge and glycosidase are topologically identical in the model.** Both
  inhibit `signal_available`, so no perturbation separates them and the model
  predicts no differential rescue. The three-way asymmetry is really two-way.
  Say this plainly.
- From a resting cell the outcome is fully deterministic; the update order never
  decides. The race is in the interception geometry, not in timing.
- Counter-arms are present from t = 0. Late interception is not represented.
- Population-level cooperativity is out of scope and matters: at least one source
  reports that inhibiting Thoeris in only ~10% of a population can lyse the whole
  population.
- Edge E16 (`NAD_depleted → NAD_past_no_return`) is the weakest edge and it is
  the one that creates irreversibility. No study demonstrates a discrete point of
  no return or measures recovery from partial depletion.
- Four sources are 2026 preprints. This is a snapshot, not a settled account.

### Figures

Current figures in `results/` are **working figures, not publication figures.**
Rebuild at publication quality — vector output, consistent typography, colourblind-safe
palette, readable at column width. Figure 4 is closest to usable. Figure 1
(the network) needs redrawing properly.

Suggested final set: (1) curated network with the three interception points;
(2) outcome across environments, both architectures; (3) the counter-arm
specificity result — this is the money figure; (4) validation summary including
the architecture split.

### Supplementary

You already have all four of the precedent's supplementary tables: `nodes.csv`,
`edges.csv`, `validation.csv`, `perturbations_ranked.csv`, plus
`curation_notes.md` and two SBML-qual files. That is a stronger supplement than
most Boolean-model papers ship. Archive the code to Zenodo for a DOI and deposit
the SBML to BioModels.

**→ CHECKPOINT 4.** Full Methods and Results draft, outlines for Introduction
and Discussion, publication figures. Stop for team review before revising.

---

## 6. Phase 6 — the presentation

Assume 12–15 minutes plus questions, for a Systems Biology course audience that
knows general systems biology but not Thoeris.

Arc:
1. Bacteria have immune systems; some commit suicide to protect the colony.
2. Thoeris: sensor → signal → effector → NAD⁺ destruction. One slide, one diagram.
3. Phages fight back — and *where* they interfere differs. This is the question.
4. The model: what a Boolean model is, in two sentences, and why it suits a
   question about logic rather than rates.
5. The result: interception point determines which rescue works.
6. The architecture finding and what it implies.
7. Honest limitations — including the sponge/glycosidase degeneracy. A talk that
   names its own weakness lands better than one that does not, and it pre-empts
   the obvious question.
8. The live app.

Make the slides visual. One idea per slide, diagrams over bullet lists, no slide
that is only text. Speaker notes separately, not on the slides.

---

## 7. Phase 7 — the web app

An interactive explorer of the model, deployed on Vercel. This is the
"something to show" and it doubles as the demo in the talk.

### 7.1 The one architectural rule

**The app must not reimplement the model by hand.** Two independent
implementations will drift, and the version a visitor sees will eventually
contradict the paper. Two acceptable routes:

- **Preferred:** generate the JavaScript rules *from*
  `model/rules.SYMBOLIC_RULES` with a small codegen script, then verify the
  generated JS against the Python model across all 8,192 states × 64
  environments × 2 architectures. `rules.verify_symbolic_rules()` already does
  exactly this check for the SBML export — copy that pattern. Ship the
  verification as a test that fails the build on mismatch.
- **Acceptable:** precompute every outcome to static JSON and ship no model
  logic at all. The full perturbation table is ~43k rows; the per-environment
  outcomes are tiny. A static site with no backend deploys cleanly on Vercel.

Do not hand-port `rules.py` to JS. If you find yourself typing out the update
rules in JavaScript, stop.

### 7.2 What it does

- Six toggles for the environment (infection, two capsid epitopes, three phage
  counter-arms) plus an architecture switch.
- The network diagram, with nodes lighting up as the cascade resolves. Let the
  user step through asynchronous updates one at a time — this is the thing that
  makes a Boolean model click for someone who has never seen one.
- Outcome readout: abort versus phage replicates, plus the NAD⁺ ladder level
  (L0 sufficient → L1 declining → L2 depleted → L3 past no return).
- A perturbation panel: force any internal node ON or OFF and see whether the
  environment flips.
- A view of the headline result: which perturbations rescue which counter-arms.

### 7.3 Scientific-honesty requirements for a public page

This is science communication on an open URL, where over-claiming is worse than
in a paper because there is no reviewer.

- Every claim on the page traces to a source, with the source named.
- State that it is a model, and that four of 2026's sources are preprints.
- The sponge/glycosidase degeneracy must be visible in the UI, not buried — if a
  user toggles sponge versus glycosidase and sees identical behaviour, the page
  must explain *why*, or it looks like a bug.
- The four validation mismatches are shown, not hidden.
- Do not imply this predicts phage-therapy outcomes. It does not; it is a
  single-cell model.
- No fabricated performance claims, no invented citations.

### 7.4 Not now

The real scientific extension is breaking the sponge/glycosidase degeneracy with
an isomer-resolved or multi-valued signal layer — the glycosidase prefers
2′cADPR, the sponges prefer 3′cADPR, and Type I signals 3′cADPR, so the biology
to do it exists. It would make the asymmetry genuinely three-way.

**Do not start it.** It is a rebuild of the signal layer plus a full re-run, and
it is scope creep against a deadline. It is a discussion paragraph and a
future-work slide, nothing more, unless the team explicitly asks.

---

## 8. Things not to do

- Do not fix the four validation mismatches by changing rules.
- Do not build a hybrid sensor architecture.
- Do not claim the model discovered that sensor architectures differ.
- Do not claim the method is novel.
- Do not cite Styles 2021 for the novelty claim.
- Do not cite Bolouri et al. 2020 (`10.1038/s41598-020-58600-8`) as the Boolean
  precedent — it is an integrative network model, not a Boolean attractor model.
- Do not let the Type II chemical-inhibition paper
  (`10.1016/j.chom.2026.01.003`) in. There are two chemical-inhibitor papers from
  overlapping author groups; only the Type I one belongs here.
- Do not reimplement the Boolean rules in JavaScript by hand.
- Do not expand to other defence systems or population dynamics.
- Do not write any identifier from memory.
- Do not skip Checkpoint 3 or Checkpoint 4.

---

## 9. Verified reference register

`phase1/curation_notes.md` §1 is the authoritative list — every entry there was
read off a retrieved page during curation. Copy identifiers from it verbatim.
The ones you will cite most:

| Short key | What it is |
|---|---|
| `10.1101/2021.01.06.425286` | Ofir et al. 2021, Nature 600:116–120. NAD⁺ depletion, ThsA N112A mutant, **and the combinatorial two-TIR dataset**. Preprint read in full. |
| `10.1038/s41586-024-07092-x` | Tamulaitiene et al. 2024, Nature. Filament assembly and the cooperative threshold. Author-hosted PDF, read in full. |
| `10.1038/s41564-025-02150-0` | Roberts et al. 2025, Nature Microbiology. Capsid sensing; the hierarchical architecture. Free preprint and free PMC copy. |
| `10.1038/s41586-022-05375-9` | Leavitt et al. 2022, Nature. Tad1 sponge; isomer potency. |
| `10.1016/j.cell.2024.12.035` | Yirmiya et al. 2025, Cell 188. Tad3–Tad6 bind ThsB. |
| `10.64898/2026.05.28.727677` | López Rivera et al. 2026, bioRxiv (PMC13232231). RyDEP glycosidase. |
| `10.64898/2026.03.01.708072` | Mishra et al. 2026, bioRxiv. Filamentation conserved in two further species. |
| `10.64898/2026.04.28.721336` | Zhang et al. 2026, bioRxiv (PMC13142419). Type I chemical inhibitors. |
| `10.1038/s41467-026-74301-8` | Garb et al. 2026, Nat Commun 17:7372. Designed ThsA binders. **Not read in full — see §4.2.** |
| `10.3390/biology12030376` | Szegvári et al. 2023, Biology 12:376. The methodological precedent for the flip framing. |

Note the two internal inconsistencies already found, recorded in
`curation_notes.md` §4: the Ofir paper gives first signal detection as 60 min in
the text and 70 min in a figure legend, and the Leavitt paper gives the isomer
potency difference as "an order of magnitude" in the main text and ~50–100× in an
extended-data legend. Do not quote a single figure for either; cite the
qualitative ordering.

---

## 10. How to start

Open your first reply with a short restatement of what the model does and what
the headline result is, in your own words, so the team can confirm you have the
right picture. Then run the seven scripts and confirm reproducibility. Then
begin Phase 4.

Report progress as you go rather than in one block at the end. Raise anything
that contradicts this document as soon as you find it rather than working
around it — the previous phase found six such contradictions in its own handoff,
and finding them early was worth more than finishing on time.
