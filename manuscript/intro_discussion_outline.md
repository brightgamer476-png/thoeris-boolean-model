# Introduction and Discussion — annotated outlines

**Outline only, deliberately.** These two sections carry the paper's framing and
its claims about what the work is worth, which are the authors' and the
supervisor's to make, not a drafting assistant's. What follows is the argument
structure with the evidence, citations, figures and hazards slotted in, for the
team to write prose from.

Methods and Results are full drafts and are in `methods.md` and `results.md`.

Citation keys are DOIs. **Status column in §4 says which were verified against a
retrieved record in this project and which were not** — do not write an
identifier that is not marked verified without checking it first.

---

# 1. Introduction

Suggested length ~700–900 words, five paragraphs.

### ¶1 — Abortive infection as a cell-suicide strategy

| | |
|---|---|
| **Point** | Bacteria carry diverse anti-phage systems. One major class is abortive infection: the infected cell destroys itself before the phage completes replication, protecting its clonal neighbours. The decision is therefore made *inside a single cell*, and it is irreversible. |
| **Cite** | `10.1146/annurev-virology-011620-040628` (Lopatina, Tal & Sorek 2020, Annu Rev Virol 7:371–384) — verified, and the natural review anchor. |
| **Optional** | `10.1016/j.tim.2023.05.002` (Aframian & Eldar 2023) argues the abi *phenotype* is a property of a particular phage–host pair rather than an intrinsic property of a system. Useful nuance. **Hazard: this paper is paywalled and was NOT read by this project.** Either read it before citing or leave it out. |
| **Caution** | Set up "single cell" and "irreversible" here — both are load-bearing later. Do **not** drift into phage therapy or population outcomes; the model speaks to neither. |

### ¶2 — Thoeris, and why Type I only

| | |
|---|---|
| **Point** | Thoeris has an unusual architecture for a defence system: a TIR-domain sensor (ThsB) detects infection and synthesises a **diffusible small-molecule second messenger**, gcADPR, which activates a separate effector (ThsA) that destroys cellular NAD⁺. Emphasise the diffusible intermediate — it is the structural reason interception is possible at a point that is not a protein–protein interface, and it is what makes the counter-arm question interesting. |
| **Cite** | `10.1101/2021.01.06.425286` (signal identity, NAD⁺ depletion, catalytic mutant); `10.1038/s41586-024-07092-x` (SLOG binding, filament assembly, cooperative activation); `10.1038/s41564-025-02150-0` (capsid as the sensed ligand). |
| **Scope** | One or two sentences only: NAD⁺ depletion is a Type I mechanism, not a general Thoeris property, and this model is Type I throughout. Cite `10.64898/2026.01.22.701046` and point to Methods §1 for the argument. The full paragraph is already drafted in `phase4/scope_justification.md` — do not duplicate it here. |
| **Caution** | No Type II/III/IV mechanism enters beyond that single boundary statement. Flag the Englert source as a preprint at first mention. |

### ¶3 — The hook: counter-measures intercept at different points

| | |
|---|---|
| **Point** | Phages fight back, and — this is the hook — **they do not all interfere at the same place.** Sensor-binding proteins occlude the ThsB active site and block signal synthesis; sponge proteins sequester the signal in transit; glycosidases cleave and destroy it. Three arms, acting at different depths in one linear cascade. |
| **Cite** | `10.1016/j.cell.2024.12.035` (Tad3–Tad6 bind ThsB); `10.1038/s41586-022-05375-9` (Tad1 sponge); `10.64898/2026.05.28.727677` (RyDEP glycosidase). |
| **The question** | If a cascade is cut at different depths, interventions that restore it should behave differently depending on where the cut was. Which intervention rescues which counter-arm has **not been addressed systematically**, because doing so experimentally would require a full intervention × counter-arm matrix. |
| **Caution** | Write "has not been addressed systematically", not "is unknown". Individual rescues have been demonstrated; what is missing is the comparison across arms. |

### ¶4 — The gap — THE PARAGRAPH TO WRITE MOST CAREFULLY

The approved framing is an **extension claim, not an absence claim**. Wording to
build from is in `phase4/novelty_search.md` §5; the search record and its stated
limits are in the same file.

Argument order:

1. Modelling of phage–bacteria interaction has largely worked at population and evolutionary scales.
2. **Within-cell modelling exists**: Arias et al. modelled restriction–modification, abortive infection and CRISPR-Cas inside individual infected cells, explicitly including the decision to commit suicide — using systems of differential equations. `10.1038/s41467-022-35203-7`
3. **Logical, attractor-based modelling of intracellular phage–bacteria decisions also exists** — but addresses the phage's own lysis–lysogeny switch, not a host defence system. `10.1186/s12859-019-2909-z`
4. The models catalogued as "logical" in the standard review of phage–bacteria modelling are **game-theoretic**, not Boolean regulatory models. `10.3389/fmicb.2021.724767`
5. Absence claim, in the project's own voice and bounded: *we are not aware of a Boolean logical model of a bacterial abortive-infection commitment, and we found no computational model of Thoeris of any type.*
6. **Then the positive argument** — why a logical model is the right instrument *for this question*, not merely an available one:
   - the cascade is a chain of discrete commitment steps ending in an irreversible latch, which is natively a logical object;
   - the question asked is about **interception order and reachability**, not rates;
   - the rate constants a kinetic model of this system would need largely do not exist, whereas the logic is well constrained by genetics.

| **Cautions — all four are hard constraints** |
|---|
| No "first" claim, in any phrasing. |
| `10.3389/fmicb.2021.724767` is cited **only** for what it contains (its logical category is game-theoretic). It must never be cited as support for a gap. |
| Do **not** claim the method is novel. Boolean modelling with attractor and perturbation analysis is decades old and is reused deliberately. The novelty is the system. |
| Do not aim the framing above a specialist systems-biology or microbiology venue. |

### ¶5 — What this paper does

| | |
|---|---|
| **Point** | One Boolean model of the Type I Thoeris single-cell decision: 19 nodes, 6 free inputs, 64 environments, 8,192 internal states each, attractors computed exhaustively; a 43,264-case single and double perturbation scan; both candidate sensor architectures built and reported; validated against 40 published observations from 8 sources. |
| **Preview** | (i) the rescue profile is set by **where** a counter-measure intercepts, not by how hard an intervention pushes; (ii) pushing the sensors harder achieves almost nothing; (iii) whether a second sensor paralog provides backup against capsid escape depends on the sensor architecture, and the two architectures fail complementary halves of the validation set. |
| **Figure** | Fig. 1 (curated network with the interception points marked). |
| **Caution** | State plainly that this is a logic model of a single cell: it does not predict population outcomes or phage-therapy efficacy. Better said here by the authors than inferred by a reviewer. |

---

# 2. Discussion

Suggested length ~1,200–1,500 words. The README limitations list is already most
of ¶5 and can be lifted nearly as-is.

### ¶1 — Interception point dominates intervention strength

| | |
|---|---|
| **Point** | The headline. Seven distinct interventions at or below `signal_available` — spanning the signal pool, the threshold, all three effector steps and both terminal NAD⁺ states — are **interchangeable**, each rescuing all three counter-arms in 29/30 of 32 infected environments. Forcing signal synthesis one step higher rescues **only** the sensor-blocker arm, in 5/6. Forcing the sensors rescues essentially nothing. |
| **Why** | They are interchangeable because they lie downstream of every interception point on an unbranched chain: once the chain is forced on below the cut, where the cut was made stops mattering. |
| **Practical reading** | Against a phage whose counter-arm genotype is unknown, act at or below the signal pool. |
| **Consistency check** | The effector-directed reagents that already exist — designed protein binders `10.1038/s41467-026-74301-8` and small-molecule inhibitors `10.64898/2026.04.28.721336` — are of exactly this class. Present this as **consistency with existing practice, not as a prediction**; those reagents were made before this model existed. |
| **Figure** | Fig. 3 (the money figure). |
| **Caution** | These are *anti-anti-phage* interventions — tools for restoring phage replication against a defended host, i.e. phage engineering, host-range broadening and transformation efficiency. That is the register Garb et al. themselves use. Do **not** frame as therapeutic outcome prediction. |

### ¶2 — The asymmetry is two-way, not three-way, and that is the model's limit

| | |
|---|---|
| **Point** | Be direct and early: sponge and glycosidase inhibit the same node, so they are topologically identical here. No perturbation separates them, and the model predicts no differential rescue. The three-way asymmetry the project set out to characterise is, in this model, two-way. |
| **Why it matters** | This caps what the counter-arm-specificity result can claim, so it belongs in the Discussion prominently rather than buried in a limitations list. It is already stated in Results §1. |
| **Forward link** | The biology needed to break the degeneracy exists (see ¶6), which turns this from a dead end into a defined next step. |
| **Caution** | Do not present the degeneracy as a biological finding. It is an artefact of a Boolean abstraction meeting two mechanisms that differ quantitatively. |

### ¶3 — Architecture-dependence, and what would settle it

| | |
|---|---|
| **THE framing constraint** | **The model did not discover that sensor architectures differ.** `10.1038/s41564-025-02150-0` reports that itself, and the conflict was recorded during curation before any code was written. What the model adds is the **functional consequence**, which the sources do not state: under parallel wiring a second paralog is genuine backup against capsid escape; under hierarchical wiring it is not, so a phage escaping the first sensor escapes the system entirely. A reviewer who knows the Roberts paper will check this sentence specifically. |
| **Three independent routes in our data** | (i) baseline — environment 5 (infection + epitope B2 only) is defended under parallel and lost under hierarchical; (ii) gain of function — `ThsB2_active = ON` flips 1 environment under parallel and 0 under hierarchical; (iii) loss of function — knocking out either sensor costs 1 of 3 defended environments under parallel but 2 of 2 under hierarchical, which is the redundancy signature read directly off the knockouts. |
| **The validation split** | Each architecture fails exactly the dataset supporting the other, and no mismatch lies outside the sensor layer (Results §6, Fig. 4). Frame as the model correctly reporting that the architecture is organism-specific. |
| **What would settle it** | Propose the decisive experiment: in a natural two-paralog Type I locus, delete paralog 1 and challenge with a phage recognised only by paralog 2. Parallel predicts retained defence; hierarchical predicts complete loss. The reciprocal deletion and a defined-epitope phage panel give the full discrimination. This is a concrete, cheap, falsifying experiment — the strongest thing a model like this can offer. |
| **Caution** | Never write "our model reveals two architectures" or any variant. |

### ¶4 — A shallow attractor landscape is itself informative

| | |
|---|---|
| **Point** | `abort_succeeds` is a reachable attractor in **all 64 environments** under both architectures, uninfected ones included, because `NAD_past_no_return` is absorbing. The attractor *inventory* therefore discriminates almost nothing; basins and occupancy from a biologically meaningful initial state carry all the signal. |
| **Second point** | Synchronous and asynchronous analyses agree in 64/64 environments, and from a resting cell occupancy is 0 or 1 everywhere — the update order never decides the fate. The race is in the interception geometry, not in timing. |
| **Generalisation (modest)** | For cascade-like defence systems terminating in an absorbing commitment, an attractor inventory may simply be the wrong summary statistic. Offer this as an observation for others building similar models. |
| **Caution** | Do **not** inflate this into a methodological contribution. One sentence, framed as an observation, then move on. |

### ¶5 — Limitations

The README list is already most of this. Keep each to a sentence or two; ¶2 and
¶4 already cover two of them, so cross-reference rather than repeat.

- **Logic, not kinetics.** No dose–response, titration or rate. The measured cooperativity of ThsA activation is evidence for the threshold node's existence, not something the model reproduces, and it rests on one study in one organism (`10.1038/s41586-024-07092-x`; `10.64898/2026.03.01.708072` extends filamentation to two further species but does not report cooperativity).
- **Sponge/glycosidase degeneracy** — cross-reference ¶2.
- **Shallow attractor landscape** — cross-reference ¶4.
- **Deterministic from a resting cell** — cross-reference ¶4. Note what a better model would need: resolution of *when* a counter-arm arrives relative to sensor firing.
- **Counter-arms are present from t = 0.** Late interception, after the sensor has already fired, is not represented. This is a real restriction on the counter-arm result's scope.
- **Population-level effects are out of scope and matter here.** ✅ *Source
  located — see §3.1.* Chemically inhibiting the immune system of only ~10% of a
  bacterial population was sufficient for phage to lyse the **entire**
  population, because abortive infection protects only as "herd immunity":
  prior epidemiological modelling indicates >90%, sometimes 99%, of cells must
  carry the defence for the population to be protected
  [`10.64898/2026.04.28.721336`]. A single-cell model cannot represent this, and
  it means a cell-level rescue result does not translate directly into a
  population-level one. **Describe the experiment accurately — see §3.1 for the
  three constraints on how this may be worded.**
- **E16 is the weakest edge** (`NAD_depleted → NAD_past_no_return`), graded low confidence, and it is the single edge that creates irreversibility. No study demonstrates a discrete point of no return or measures recovery from partial depletion. Say plainly that the model's central commitment step is its least-supported one.
- **Snapshot, not a settled account.** Four sources are 2026 preprints.
- **Single cell only.** No population dynamics, no other defence systems, no phage-therapy outcomes.

### ¶6 — The obvious next extension

| | |
|---|---|
| **Point** | Break the sponge/glycosidase degeneracy with an isomer-resolved or multi-valued signal layer. The biology to do it exists: the glycosidase prefers 2′cADPR while the non-enzymatic sponges bind 3′cADPR more tightly, and Type I signals 3′cADPR. That predicts the sponge arm is intrinsically better matched to Type I than the glycosidase arm — which would make the counter-arm asymmetry genuinely three-way. |
| **Cite** | `10.64898/2026.05.28.727677` (opposing isomer preferences; curation conflict C8); `10.1038/s41586-022-05375-9` (isomer potency ordering). |
| **Caution — hard** | The two sources give inconsistent potency figures for the isomer difference ("an order of magnitude" in main text vs ~50–100-fold in an extended-data legend of the same paper; curation C3). **Quote no single fold-figure.** Cite the qualitative ordering 1″–3′ ≫ 1″–2′ only. |
| **Caution** | This is a future-work paragraph and nothing more. It is a rebuild of the signal layer plus a full re-run and has deliberately not been started. |

### ¶7 — Close

Modest and accurate: an established framework applied to a system that had not
been modelled. The contribution is the interception-point asymmetry, its
architecture dependence, and a curated, validated, reproducible network that
others can extend. One sentence on the model and curation record being available
as supplementary material.

---

# 3. Open items

## 3.1 RESOLVED — the ~10% population claim, and how it may be written

The claim was previously unsourced in this project. **It has been traced**, by
reading the full text at PMC on 15 December 2026:

> Zhang C, Sabonis D, Cai Y, Zang Z, Tamulaitiene G, Gerdt JP. *Chemical
> suppression of a bacterial immune system revives repressed phages.* bioRxiv,
> posted 28 April 2026. DOI `10.64898/2026.04.28.721336`, PMID 42094371,
> PMCID PMC13142419. **Preprint, not peer reviewed.**

This is the Type I chemical-inhibitor paper already in the curation register —
**not** the excluded Type II chemical-inhibition paper (`curation_notes.md` §3,
R6). Confirmed by PMCID.

The paper carries a results section headed "Inhibition of abortive infection in
only 10% of cells collapses the entire bacterial population", which states:
*"when the immune system of only 10% of the bacteria was inhibited, the entire
population was eventually lysed"*. The motivating premise, attributed by the
authors to prior epidemiological modelling, is that >90% — sometimes 99% — of
bacteria must possess the defence for the population to be protected.

**Three constraints on how this may be written. All three matter.**

1. **It is not a pure Type I experiment, and must not be described as one.** The
   demonstration mixed two otherwise-identical *B. subtilis* strains, one
   carrying the type I Thoeris system of that paper and one carrying a type II
   Thoeris system from *Bacillus amyloliquefaciens* Y2, challenged with phage
   SPO1. 1:9 and 9:1 mixtures were each treated with the inhibitor of the
   **minor** strain only. So "inhibiting 10%" means inhibiting the minority
   strain's system. Write it as a result about **abortive infection generally**,
   which is what it is, and which is all the limitation needs.
2. **The >90% figure is not their measurement.** The authors attribute it to
   prior epidemiological modelling work. Attribute it the same way, or cite
   those sources directly after reading them — do not present it as an
   experimental result of this paper.
3. **Do not follow the companion citation.** The passage cites the authors'
   previous type II inhibitor (IP6C) as reference [15]. The reference list was
   not present in the retrieved full text, so **the identity of [15] is not
   established** and must not be guessed. Given R6 — two chemical-inhibitor
   papers from overlapping author groups, only the Type I one in scope — treat
   that citation as out of bounds unless someone resolves and checks it. The
   population point stands on the Zhang paper alone and needs nothing further.

Because the claim sits in the limitations, where its whole function is to mark
the boundary of what a single-cell model can say, framing it as a general
abortive-infection result is both accurate and sufficient. No Type II mechanism
enters the model, the Results or the argument.

## 3.2 Still open

1. **Decide whether to cite Aframian & Eldar 2023** (Intro ¶1). It is paywalled
   and unread by this project.

*(The Garb article number is no longer outstanding: 7372, confirmed from
Crossref on 15 December 2026. See `phase4/garb_reopen.md`.)*

# 4. Citation status

| Key | Used in | Status |
|---|---|---|
| `10.1146/annurev-virology-011620-040628` | Intro ¶1 | **Verified** this session (PubMed, PMID 32559405) |
| `10.1038/s41467-022-35203-7` | Intro ¶4 | **Verified** (PMID 36456580, full text read) |
| `10.1186/s12859-019-2909-z` | Intro ¶4 | **Verified** (PMID 31151381) |
| `10.64898/2026.01.22.701046` | Intro ¶2 | **Verified** (bioRxiv API + page) |
| `10.1038/s41467-026-74301-8` | Disc ¶1 | **Verified** (PMID 42270677; article number 7372 confirmed from Crossref). Cite as Nat Commun 17(1):7372 (2026) |
| `10.3389/fmicb.2021.724767` | Intro ¶4 | From curation register §1 — verified in the Phase 1 session |
| `10.1101/2021.01.06.425286` | Intro ¶2, Disc ¶3 | From curation register §1 |
| `10.1038/s41586-024-07092-x` | Intro ¶2, Disc ¶5 | From curation register §1 |
| `10.1038/s41564-025-02150-0` | Intro ¶2, Disc ¶3 | From curation register §1 |
| `10.1038/s41586-022-05375-9` | Intro ¶3, Disc ¶6 | From curation register §1 |
| `10.1016/j.cell.2024.12.035` | Intro ¶3 | From curation register §1 |
| `10.64898/2026.05.28.727677` | Intro ¶3, Disc ¶6 | From curation register §1 |
| `10.64898/2026.04.28.721336` | Disc ¶1, Disc ¶5 | **Verified** this session (PMCID PMC13142419, full text read); preprint |
| `10.64898/2026.03.01.708072` | Disc ¶5 | From curation register §1 |
| `10.1016/j.tim.2023.05.002` | Intro ¶1 (optional) | In register, **paywalled and NOT read** |
| `10.3390/biology12030376` | Methods §5.1 only | From curation register §1 |
