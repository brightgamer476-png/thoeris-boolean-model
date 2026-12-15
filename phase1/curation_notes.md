# Phase 1 curation notes — Type I Thoeris Boolean model

Curation session date: 6 December 2026. Every identifier below was read off a page
retrieved during this session. Nothing here is written from memory. Where a source
could not be opened, that is stated rather than worked around.

---

## 1. Source register (verified in session)

Short keys are what `edges.csv` cites.

| Key | Citation | How verified | Access |
|---|---|---|---|
| `10.1101/2021.01.06.425286` | Ofir G, Herbst E, Baroz M, Cohen D, Millman A, Doron S, Tal N, Malheiro DBA, Malitsky S, Amitai G, Sorek R. *Antiviral activity of bacterial TIR domains via immune signalling molecules.* Nature 600(7887):116–120 (2021), DOI `10.1038/s41586-021-04098-7` | Crossref record retrieved; bioRxiv preprint full text read | Preprint full text free; journal version not read |
| `10.1038/s41586-024-07092-x` | Tamulaitiene G, Sabonis D, Sasnauskas G, Ruksenaite A, Silanskas A, Avraham C, Ofir G, Sorek R, Zaremba M, Siksnys V. *Activation of Thoeris antiviral system via SIR2 effector filament assembly.* Nature (2024) | Author-hosted PDF read in full | **Full text free** — see §5, P5 |
| `10.1038/s41564-025-02150-0` | Roberts CG, Fishman CB, Zhang Z, Banh DV, Patel DJ, Marraffini LA. *Bacterial TIR-based immune systems sense phage capsids to initiate defense.* Nature Microbiology, online 24 Oct 2025 | Peer-reviewed version read via PMC; preprint `10.1101/2024.07.29.605636` (PMC11312562) also read | **Both free** — see §5, P5 |
| `10.1038/s41586-022-05375-9` | Leavitt A, Yirmiya E, Amitai G, Lu A, Garb J, Herbst E, Morehouse BR, Hobbs SJ, Antine SP, Sun ZJ, Kranzusch PJ, Sorek R. *Viruses inhibit TIR gcADPR signalling to overcome bacterial defence.* Nature (2022) | Author-hosted PDF read in full | Free |
| `10.1016/j.cell.2024.12.035` | Yirmiya E, Hobbs SJ, Leavitt A, Osterman I, Avraham C, Hochhauser D, Madhala B, Skovorodka M, Tan JMJ, Toyoda HC, Chebotar I, Itkin M, Malitsky S, Amitai G, Kranzusch PJ, Sorek R. *Structure-guided discovery of viral proteins that inhibit host immunity.* Cell 188 (2025) | Author-hosted PDF read in full | Free |
| `10.1101/2023.05.01.538930` | *Phages overcome bacterial immunity via diverse anti-defense proteins.* bioRxiv (2023) — Tad2 sponge | Preprint page retrieved | Free |
| `10.64898/2026.05.28.727677` | López Rivera M, Chang RB, Lewis CM, Hadary R, Kovalski JM, Freeman KG, Sun ZYJ, Sorek R, Hatfull GF, Kranzusch PJ. *Phage RyR-domain proteins degrade ADPR-based immune signals and fuel NAD+ synthesis.* bioRxiv (2026); PMID 42244614, PMCID PMC13232231 | PMC full text read | Free |
| `10.64898/2026.03.01.708072` | Mishra BP, Masic V, Mosaiab T, Belani H, Conroy T, Brillault L, Swarbrick CMD, Zang Z, Kobe B, Shi Y, von Itzstein M, Gerdt JP, Ve T. *Filament formation is a conserved mechanism of Thoeris SIR2 effector activation.* bioRxiv (2026) | Preprint full text read | Free |
| `10.64898/2026.04.28.721336` | Zhang C, Sabonis D, Cai Y, Zang Z, Tamulaitiene G, Gerdt JP. *Chemical suppression of a bacterial immune system revives repressed phages.* bioRxiv, posted 28 Apr 2026; PMID 42094371, PMCID PMC13142419, CC BY-NC 4.0 | PMC full text read | Free; **preprint, not peer reviewed** |
| `10.1038/s41467-026-74301-8` | Garb J, Adams DW, Yardeni EH, Blokesch M, Sorek R. *Synthetically designed anti-defense proteins overcome barriers to bacterial transformation and phage infection.* Nature Communications 17(1):7372 (2026); PMID 42270677, PMCID PMC13402655 | Metadata from PubMed record, publisher page and two institutional listings; key results from publisher and PMC page text | Open access; **full text not opened directly — see §6** |
| `10.3390/biology12030376` | Szegvari G, Dora D, Lohinai Z. *Effective Reversal of Macrophage Polarization by Inhibitory Combinations Predicted by a Boolean Protein–Protein Interaction Model.* Biology 12(3):376 (2023) | Crossref record and publisher full text read | Open access |
| `10.1016/j.tim.2023.05.002` | Aframian N, Eldar A. *Abortive infection antiphage defense systems: separating mechanism and phenotype.* Trends in Microbiology 31(10):1003–1012 (2023) | Crossref record retrieved | Not read (paywalled); not cited for any edge |
| `10.3389/fmicb.2021.724767` | Styles KM, Brown AT, Sagona AP. *A Review of Using Mathematical Modeling to Improve Our Understanding of Bacteriophage, Bacteria, and Eukaryotic Interactions.* Frontiers in Microbiology 12:724767 (2021) | Publisher full text read | Open access |

Short keys `PMC11312562`, `PMC13232231`, `PMC12578639` appear alongside DOIs in
`edges.csv` where the PMC copy is the version actually read.

---

## 2. UNSUPPORTED edges — excluded from the running model, reported here

Per the hard constraints, these are edges that a mechanistic reading suggests
should exist but that the accessible literature does not support. None of them is
in `edges.csv`.

### U1 — `nad_regeneration` → `NAD_sufficient` / → ¬`NAD_past_no_return` (post-effector rescue)

**This is the prompt's fourth counter-arm, and it is not supported as described.**

The handoff prompt specifies a counter-arm of "NAD⁺-regeneration pathways restoring
the metabolite after ThsA has already fired", and the Phase 3 target list says
signal-cleaving glycosidases "can additionally regenerate NAD⁺". What
`10.64898/2026.05.28.727677` actually shows:

- The cleavage product ADP-ribose is converted to NAD+ **in vitro**, using purified
  salvage enzymes plus nicotinamide.
- No NAD+ measurement in infected cells is reported.
- No experiment tests whether NAD+ is restored **after** a Thoeris effector has
  already depleted it.
- The in vivo evidence concerns prevention of signalling, i.e. destruction of the
  signal upstream of the effector. The link to restoring NAD+ for viral replication
  is framed as a proposal in the discussion.

So the mechanism is real biochemistry but it is **upstream signal destruction with an
in-vitro salvage demonstration**, not post-effector rescue. Encoding it as a node
acting on NAD+ state downstream of the effector would assert something no source
shows. It is therefore excluded. Edge `E09` carries the supported part (signal
destruction) and its `notes` field explicitly blocks inheritance of the NAD+ claim.

Consequence for the model: design commitment (b) justifies multi-level NAD+ partly as
giving "the regeneration arm something real to race against". That rationale no longer
holds. The multi-level encoding is still worth keeping, for two independent reasons —
irreversibility of the abort is separately (if weakly) supported, and a single Boolean
NAD+ node cannot represent the ordering at all — but the stated justification needs
rewriting. See decision D2.

### U2 — `tad8` → `ThsA_filament` (phage protein binding the effector directly)

The prompt's counter-arm (a) covers phage proteins binding "the ThsB sensor **or the
ThsA effector** directly (the Tad3–Tad8 families)". In `10.1016/j.cell.2024.12.035`:

- Tad3, Tad4, Tad5 and Tad6 all bind **ThsB**. None binds ThsA.
- Tad7 binds ThsB.
- Tad8 binds ThsA — but it is a **Type II** anti-defence protein, modelled against the
  Type II macro-domain effector pocket, and supported by structure prediction plus
  plaque assays rather than an experimental structure.
- Among the Type I candidates one was predicted to bind ThsA, but none of the four
  verified inhibitors did.

Hard constraint 2 forbids a Type II finding entering the Type I model. Tad8 is
therefore excluded. **There is no verified phage-encoded Type I ThsA-binding inhibitor
in the accessible literature.** See prompt contradiction P1 for what replaces it.

### U3 — `NAD_sufficient` → `phage_replicates`

Mechanistically plausible: phage replication draws on host NAD+-dependent metabolism.
No Type I Thoeris source demonstrates that NAD+ sufficiency is rate-limiting for
phage replication in this system. Excluded. `E19` is deliberately written as
infection AND NOT abort so that the output layer closes without this assertion.

### U4 — `ThsB1_active` → `ThsB2_active` (recruitment edge)

Supported in the staphylococcal system only (first paralog binds capsid, forms a 1:1
subcomplex, recruits and stimulates the second; the two do not interact without
capsid). Not shown in any *Bacillus* Type I system, and the architecture it implies
contradicts the *B. dafuensis* result. Excluded from the default model but it is the
single edge that converts the default architecture into the alternative one — see D1.

---

## 3. Edges considered and rejected

| ID | Rejected edge | Reason |
|---|---|---|
| R1 | His-ADPR as a Type I activating signal | Type II signal. Hard constraint 2. |
| R2 | N7-cADPR → caspase effector | Type IV. Hard constraint 2. |
| R3 | Separate node for 2′cADPR as a Type I activator | 2′cADPR activates Type I ThsA far less potently than the 1″–3′ isomer. Kept as isomer bookkeeping in `edges.csv`, not as a node. |
| R4 | Small-molecule effector inhibition as a phage counter-arm | Chemical, not phage-encoded. Belongs in the Phase 2 perturbation scan, not in the environment. See D3. |
| R5 | Designed protein binders as a phage counter-arm | Engineered, not phage-encoded. Same treatment as R4. |
| R6 | Type II chemical-inhibition results (`10.1016/j.chom.2026.01.003`, Cell Host & Microbe 2026) | **Near-miss hazard.** A separate paper from an overlapping author group inhibits **Type II** Thoeris and carries phage-therapy and *Pseudomonas* results. It is easy to conflate with the Type I chemical paper `10.64898/2026.04.28.721336`. Excluded entirely. |
| R7 | Transmembrane / growth-arrest effector route | Type II mechanism. Hard constraint 2. |
| R8 | Population-level phage spread edges | Out of scope by instruction: single-cell logic model only. |

---

## 4. Literature conflicts and internal inconsistencies

**C1 — Sensor-layer architecture. Three organisms, three architectures.** The most
consequential conflict found.

| System | Architecture | Evidence |
|---|---|---|
| *B. dafuensis* FJAT-25496 (`10.1101/2021.01.06.425286`) | **Parallel, OR-like.** Two TIR paralogs with complementary phage specificities, each sufficient with the effector against its own phage subset; both together cover all four phages. | Defence phenotype across four phages |
| *S. aureus* Sau-Thoeris (`10.1038/s41564-025-02150-0`) | **Hierarchical, AND-like.** First paralog recognises capsid, recruits the second, which supplies cyclase activity. Neither alone supports defence; the catalytic mutant of the *first* does not disrupt immunity. | Operon constructs, point mutants, pull-downs |
| *S. equi* Seq-Thoeris (same source) | **Single effective sensor.** First paralog alone sufficient against the tested phage; its catalytic mutants abolish defence while the second paralog's mutant does not. | Point mutants, plaque assays |

The roles of "paralog 1" and "paralog 2" are not merely different between the first
two systems — they are reversed with respect to which one is catalytic. The biology
does not settle which architecture a generic Type I model should use. See D1.

**C2 — Timing inconsistency inside `10.1101/2021.01.06.425286`.** The results text
places first detection of the signal at 60 minutes post-infection; the Figure 3
legend says 70 minutes. Recorded rather than resolved. Phase 3 validation rows that
depend on signal timing must cite whichever the final published version states, and
must not average or widen the two.

**C3 — Isomer potency inconsistency inside `10.1038/s41586-022-05375-9`.** The main
text describes the 1″–3′ isomer as activating the effector about an order of
magnitude more efficiently than the 1″–2′ isomer; an Extended Data legend gives
roughly 50–100-fold. The two are not consistent. No single fold-figure should be
quoted; the qualitative ordering (1″–3′ ≫ 1″–2′) is what the model uses.

**C4 — Is filament assembly absolutely required?** `10.1038/s41586-024-07092-x` calls
helical assembly "obligatory for ThsA catalysis". `10.64898/2026.03.01.708072` reports
that tetramer fractions retain low activity, i.e. the requirement is strong but not
absolute. The Boolean abstraction sets basal activity to 0, which is a simplification
in the direction of a cleaner switch. Recorded in `E13`.

**C5 — Cooperativity is single-source.** The quantitative switch-like, highly
cooperative signal response underpinning design commitment (c) comes from
`10.1038/s41586-024-07092-x` only. `10.64898/2026.03.01.708072` extends filamentation
to two further species but does **not** report cooperativity, a threshold or a
switch-like response in those terms. The threshold node therefore rests on one study
in one organism.

**C6 — Publication-date discrepancy for `10.1038/s41467-026-74301-8`.** The PubMed
record gives 10 June 2026; an institutional research-output listing gives 27 July
2026. Use the PubMed date and re-verify before any manuscript.

**C7 — Host strain is not constant across Type I studies.** The same *B. cereus*
MSX-D12 system is assayed in *B. subtilis* BEST7003 in some studies and in
*B. subtilis* RM125 in the chemical-inhibitor work. Recorded in
`organism_shown_in`; not pooled silently.

**C8 — Counter-arm isomer preferences run in opposite directions.** Within
`10.64898/2026.05.28.727677`, the glycosidase prefers 2′cADPR while its non-enzymatic
sponge relatives bind 3′cADPR more tightly. Since Type I signals 3′cADPR, this
predicts the sponge arm is intrinsically better matched to Type I than the glycosidase
arm — and the authors report weaker in vivo evasion of Type I than of the 2′cADPR
system. **This is a biologically grounded source of exactly the perturbation
asymmetry the project is looking for, and it should be preserved in Phase 2 rather
than smoothed away.**

---

## 5. Contradictions with the handoff prompt

Raised here as instructed, rather than worked around.

**P1 — Counter-arm (a) conflates two interception points, and its effector half is
Type II.** The prompt treats "Tad3–Tad8" as one input acting at one point. In fact
Tad3–Tad7 bind the sensor and only Tad8 binds an effector, and Tad8 is Type II, which
the prompt's own hard constraint excludes. Two consequences:

- The phage-encoded direct-protein-binding arm in Type I is **sensor-directed only**
  (`tad_sensor_blocker` → `signal_synthesised`).
- Effector-directed interception exists, but only as **engineered or chemical
  intervention**: designed protein binders (`10.1038/s41467-026-74301-8`) and small
  molecules CB-1 / NCI-2 (`10.64898/2026.04.28.721336`).

This is a better structure than the prompt's, not a loss. Phage counter-arms become
environment inputs; effector-directed interception becomes a **perturbation** — which
is exactly what Phase 2's scan already does by forcing `ThsA_filament` to 0. It also
sharpens the headline asymmetry: an intervention at the effector is downstream of all
three phage arms and so should flip environments that upstream interventions cannot.

**P2 — Counter-arm (d), post-effector NAD+ rescue, is unsupported.** See U1. The
prompt's four-input counter-arm scheme reduces to three phage arms.

**P3 — Design commitment (d) assumes one of three competing sensor architectures.**
See C1. The prompt states paralogs have "different phage specificities converging on
a single effector", which is the *B. dafuensis* reading. The staphylococcal system
shows the opposite. Needs a team decision — D1.

**P4 — The Phase 3 "one target to verify" dataset exists.** The prompt says a
combinatorial genetic dataset across sensor/effector mutant combinations "has not been
confirmed to exist" and instructs that it be dropped if not found. It was found, in a
freely readable source:

- `10.1101/2021.01.06.425286`: effector + paralog 1, effector + paralog 2, and
  effector + both paralogs, each challenged against four phages, with a crossed
  specificity pattern. This is a genuine combinatorial **sensor-layer** dataset and it
  directly tests the combinatorial sensor design.
- `10.1038/s41564-025-02150-0` adds combinatorial operon and point-mutant data across
  seven phages, including a non-permissive phage, in two organisms.

It is not a thsA/thsB1/thsB2 knockout matrix as the proposal imagined, so the
proposal's wording was wrong, but the substance is available. **It should be the
primary Phase 3 validation target.** The caution in the prompt against substituting a
"vaguely similar single-mutant dataset" is respected: these are genuinely
combinatorial, not single-mutant.

**P5 — Two access notes are wrong, in the project's favour.**

- Reference 2 (`10.1038/s41586-024-07092-x`) is described as likely paywalled with no
  free full text confirmed, and the prompt instructs recording that it was not read in
  full. An author-hosted PDF carries the complete article including methods and
  extended data. It **was** read in full, so that instruction no longer applies and
  design commitment (c) now rests on a directly read primary source.
- Reference 3 (`10.1038/s41564-025-02150-0`) is described as likely paywalled. Both a
  free preprint and a free peer-reviewed PMC copy exist; both were read.

**P6 — Reference 16 does not support the novelty claim it is cited for.** The prompt
says `10.3389/fmicb.2021.724767` "supports the claim that existing logical models in
this field operate at the population level, leaving the single-cell niche open", and
instructs confirming this. It does not support it:

- The review's four categories are logical, network, reaction-rate and complex/spatial
  — as the prompt says.
- But its "logical" category means **game-theoretic** analysis, not Boolean regulatory
  network modelling. These are different methods.
- Of its two logical examples, one is population-level (phage versus mutant
  populations) and the other is an intracellular, single-bacterium host–pathogen game.
  The second cuts against a blanket population-level claim.
- The review nowhere states that the single-cell niche for logical models of bacterial
  defence is unexplored.

**The novelty framing cannot be cited to this review.** It must either be restated as
an explicit absence-of-evidence claim in the project's own voice ("we are not aware of
an intracellular logical model of an abortive-infection decision; this review's
logical category covers game-theoretic models only") or supported by a different
source. Flagged now because the project's whole positioning rests on it.

**P7 — The prompt's DOI correction for reference 11 is right.** Crossref returns
Aframian & Eldar, Trends in Microbiology 31(10):1003–1012 (2023) for
`10.1016/j.tim.2023.05.002`. The `.011` suffix noted in the prompt as wrong is indeed
wrong.

**P8 — Three primary counter-arm sources are missing from the reference list.** The
prompt's reference 9 is a Type IV paper offered for orientation on the anti-defence
taxonomy, with an instruction to trace its citations to Type I primaries. Done; the
primaries are `10.1038/s41586-022-05375-9` (first sponge), `10.1101/2023.05.01.538930`
(second sponge) and `10.1016/j.cell.2024.12.035` (sensor-binding inhibitors). All
three are freely readable and all three are now cited directly. Reference 9 itself was
not needed and was not used.

**P9 — Input count changes.** The prompt budgets seven free inputs and 2⁷ = 128
environments. After excluding the unsupported regeneration arm, the model has **six**
free inputs and **64** environments. Internal nodes: 13, so 8,192 internal states per
environment and 524,288 states overall — comfortably inside the prompt's exhaustive
-computation bound.

---

## 6. What could not be read

- `10.1038/s41467-026-74301-8` (Garb et al.): the full text at PMC and at the
  publisher both failed to open during this session (repeated client errors, not a
  paywall — the article is open access). Metadata was verified from the PubMed record,
  the publisher landing page and two institutional listings, which agree. The two
  results used are from publisher and PMC page text: Thoeris reduces the plating
  efficiency of phage SBSphiJ by five orders of magnitude; five binder proteins
  overcome Type I Thoeris; two of the five abolish defence, restoring plating
  efficiency to roughly the control level; pull-downs show direct interaction between
  the effector and the synthetic proteins. **These should be re-checked against the
  full text before Phase 3 uses them as validation rows.**
- `10.1016/j.tim.2023.05.002` and `10.1038/s41579-023-00934-x`: paywalled, not read,
  not cited for any edge.
- Reference 17 (Type II growth-arrest preprint): retrieved only as a search result.
  Not needed — the Type I scope decision is already carried by the sources above.

---

## 7. Modelling choices the biology does not settle

**D1 — Sensor integration logic. Needs a team decision.**

Three architectures, three organisms (C1). Options:

1. **Parallel / OR (recommended default).** Each paralog independently activates the
   shared signal pool. Matches the *B. dafuensis* data, matches the prompt's design
   commitment (d), and is the only architecture with a combinatorial phage-specificity
   dataset to validate against (P4).
2. **Hierarchical / AND.** Paralog 1 recognises, recruits paralog 2, which catalyses;
   neither alone suffices. Matches the staphylococcal system. Implemented by adding
   U4 and changing `E05` to require both.
3. **Architecture as a reported variable.** Run both and report how counter-arm
   asymmetry differs between them.

Recommendation: build option 1 as the primary model and option 2 as a named variant,
then report both — option 3 in practice. The cost is one extra model run per
environment, which is negligible at this state-space size, and it converts an
awkward literature conflict into a result. A model that silently picks one
architecture is the version a reviewer will attack.

> **DECIDED (team, 6 Dec 2026): build both, report both.** Parallel/OR is the
> primary architecture; hierarchical/AND is a named variant implemented by adding
> edge U4 (`ThsB1_active` → `ThsB2_active`) and changing `E05` to require both
> sensors. Every Phase 2 result is to be reported for both architectures, and the
> comparison between them is a reportable result in its own right. Neither
> architecture may be presented as the settled biology.

> **DECIDED (team, 6 Dec 2026) on the regeneration arm: dropped from the model
> entirely**, documented here as UNSUPPORTED (U1). No seventh input, no sensitivity
> arm. The model has 6 free inputs and 64 environments. If someone later demonstrates
> post-effector NAD+ restoration in cells, the arm can be added then; until then the
> model asserts nothing about it. Any write-up must state that the fourth counter-arm
> in the original design was dropped for want of evidence, rather than quietly
> shipping three arms as though four were never intended.

**D2 — Multi-level NAD+ is retained, but its justification must be rewritten.**
Design commitment (b) is still right: a single Boolean NAD+ node cannot express the
ordering, and irreversibility is what makes the abort an abort. But the prompt's
stated reason — giving the regeneration arm something to race against — is void
(U1). The honest justification is that the ordering encodes irreversibility of a
metabolic commitment, and that `E16`, the step that actually creates the
irreversibility, is the weakest edge in the model.

Ordering constraint to encode explicitly in Phase 2:
`NAD_past_no_return → NAD_depleted`, and `NAD_depleted → ¬NAD_sufficient`, giving
three legal states: sufficient / depleted / depleted-and-past-no-return.
`NAD_past_no_return` is a latch: once 1 it never returns to 0.

**D3 — Effector-directed interception is a perturbation, not an input.** See P1. Both
supporting sources are interventions an experimenter applies, not phage genotypes.
Treating them as perturbations keeps the environment space to phage genotypes and
gives Phase 3 two quantitative validation rows.

**D4 — Threshold and availability nodes are abstractions.** `signal_available` (`E07`)
and the output closure (`E19`) carry no biological claim; they exist so that the
interception arms act at distinct points and so the two fates are mutually exclusive
by construction. Both are marked low-confidence and declared as modelling choices in
`edges.csv`.

**D5 — The all-inputs-off environment is kept.** The methodological precedent
(`10.3390/biology12030376`) enumerates 2⁹ − 1 = 511 input combinations, excluding the
empty set. Here the all-off case is the uninfected cell, which is a meaningful
negative control that should produce no abort and no replication. All 2⁶ = 64
combinations are kept.

**D6 — The flip criterion cannot be copied from the precedent.** The precedent defines
a flip on a continuous polarisation index: opposite signs with magnitude above 0.2,
under synchronous updating only. This model has two discrete mutually exclusive output
nodes and the prompt requires asynchronous and stochastic analysis. The criterion must
be adapted, not inherited — proposed form, to be fixed before Phase 2 runs and written
into the deliverable:

> A perturbation flips an environment if, without it, stochastic attractor occupancy
> of `abort_succeeds` is below *f* = 0.5, and with it that occupancy is at or above
> *f* = 0.5. The same *f* is used for every environment and for both sensor
> architectures.

**DECIDED (team, 6 Dec 2026): *f* = 0.5**, fixed in advance of any run. "Dominated by"
in the prompt's flip definition therefore means "reached by a majority of stochastic
trajectories". Three constraints follow and must hold in Phase 2:

- *f* is fixed before the scan runs and is not tuned afterwards. If a later sweep over
  *f* is wanted, it is reported as a robustness check alongside the *f* = 0.5 result,
  never as a replacement for it.
- The flip test is run under stochastic occupancy, and each flip is additionally
  checked for whether it holds under exhaustive asynchronous attractor analysis. The
  prompt asks for both; disagreement between them is reported, not reconciled.
- Trajectory count and random seed are recorded with every occupancy figure.

The relationship to the precedent — same flip-relative-to-input-combination framing,
different output representation, and asynchronous plus stochastic rather than
synchronous — is to be stated explicitly in the write-up, as the prompt requires.

---

## 8. Expected-asymmetry sanity check

Design commitment: if every perturbation behaves identically across counter-arms, the
model is too simple and that should be said rather than dressed up as a finding. From
the wiring alone, the model should produce these asymmetries. If it does not, the
encoding is wrong.

| Counter-arm | Point of action | Should be rescued by | Should NOT be rescued by |
|---|---|---|---|
| Sensor blocker | signal synthesis | second paralog (OR architecture only), threshold lowering | signal-pool interventions downstream of synthesis |
| Sponge | signal availability | threshold lowering, raising signal synthesis | second paralog |
| Glycosidase | signal availability | same as sponge, but weaker because of 3′cADPR mismatch (C8) | second paralog |
| Effector interception (perturbation) | filament assembly | nothing upstream | all three upstream arms |

The sensor blocker should be the one arm whose rescue depends on sensor architecture —
which is what makes D1 worth reporting rather than resolving arbitrarily.

---

## 9. Checkpoint 1 status

Deliverables: `nodes.csv` (19 nodes), `edges.csv` (19 edges), this file.
Phase 2 has not been started. No update rules have been written, no code beyond the
CSV generator, and no model has been run.

**Resolved at Checkpoint 1 (team, 6 Dec 2026):**

| | Decision |
|---|---|
| D1 sensor architecture | Build both; parallel/OR primary, hierarchical/AND named variant; report both |
| D2 regeneration arm | Dropped from the model; documented as UNSUPPORTED. 6 inputs, 64 environments |
| D6 flip criterion | *f* = 0.5 stochastic occupancy of `abort_succeeds`, fixed in advance |

**Still outstanding — Phase 2 is blocked on this:** sign-off on the node and edge
lists themselves. The three decisions above settle how the model is wired where the
literature was ambiguous; they are not a review of the 19 nodes and 19 edges. The
checkpoint exists so that a human reads the curated network before anything is
encoded, with particular attention to:

- **E16** (`NAD_depleted` → `NAD_past_no_return`), low confidence, the step that
  creates irreversibility and the weakest claim in the model.
- **E03 / E05**, medium confidence, where paralog specificity is inferred from
  defence phenotype rather than demonstrated binding.
- **E07 / E19**, declared modelling conveniences with no biological content.
- Whether the **novelty framing** (P6) is reworded or re-sourced, since the cited
  review does not support it.
- Whether the three **primary counter-arm sources** missing from the original
  reference list (P8) are formally added to the project bibliography.
