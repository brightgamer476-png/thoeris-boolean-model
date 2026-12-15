# Methods

*Full draft, Phase 5. Every number in the companion Results draft is reproduced
from `results/`; nothing is quoted from memory. Citation keys are DOIs, matching
`phase1/curation_notes.md` §1, which is the project's verified source register.*

---

## 1. Scope

The model represents Type I Thoeris only. In Type I, the effector ThsA carries a
sirtuin (SIR2) domain together with an SMF/DprA-LOG (SLOG) ligand-binding domain,
is activated by the 1″–3′ isomer of cyclic ADP-ribose (3′cADPR) produced by a
TIR-domain ThsB sensor, and kills the infected cell by cleaving NAD⁺
[`10.1101/2021.01.06.425286`, `10.1038/s41586-024-07092-x`]. The terminal
commitment step modelled here — an ordered, latching descent of NAD⁺ — is
therefore a Type I-specific mechanism rather than a general property of Thoeris,
and the model must not be read as describing Thoeris as a whole.

Type II ThsA instead carries a Macro domain and predicted transmembrane domains
and responds to a distinct, histidine-linked ADP-ribose signal. That this
difference is functional and not merely architectural was shown directly by
Englert et al., who characterised a Type II system from *Escherichia coli*
ATCC 25922: phage infection drove growth arrest, but direct measurement of
cellular NAD⁺ by a colorimetric lactate-dehydrogenase cycling assay, sampled at
several points across the infection cycle, detected no significant change, and
standard markers of cell death and of membrane depolarisation were likewise
absent. Their conclusion is that the system "does not involve cellular NAD⁺
depletion during phage defence, suggesting an alternate mode of antiviral
activity" [`10.64898/2026.01.22.701046`]. A model whose output layer is NAD⁺
depletion consequently cannot be generalised across Thoeris types, and we
restrict it to Type I rather than assume the Type I mechanism holds elsewhere.
We note that this evidence is a single system reported in a preprint that has
not been peer reviewed; the scope restriction it supports is, however, the
conservative choice in either case, since it narrows rather than widens the
model's claims.

Type III and Type IV findings are likewise excluded. Near-misses that were
identified and deliberately kept out — including a Type II phage protein that
binds a ThsA effector, a Type II chemical-inhibition study from an overlapping
author group, and His-ADPR as an activating signal — are itemised with reasons in
`curation_notes.md` §3.

## 2. Curation

The network was curated before any code was written. The procedure, the full
evidence trail and every judgement call are recorded in
`phase1/curation_notes.md`, which we provide as supplementary material; it is
substantially more complete than a conventional methods section permits, and we
recommend it to readers who wish to audit the model rather than take it on
trust.

Three features of the curation bear on how the model should be read.

**Edges were included only on direct evidence.** Every edge in `edges.csv`
carries a source DOI, a one-line mechanism, the organism the result was shown
in, the cADPR isomer where relevant, a confidence grade, and a paraphrase of the
supporting evidence. Where a mechanistic reading suggested an edge that the
accessible literature did not support, the edge was excluded and recorded as
UNSUPPORTED rather than included speculatively. Four such edges are documented
(`curation_notes.md` §2).

**One counter-arm from the original design was dropped.** The project was
designed around four phage counter-measures, the fourth being post-effector
NAD⁺ regeneration. The cited work shows the cleavage product ADP-ribose being
converted to NAD⁺ *in vitro* using purified salvage enzymes; it reports no NAD⁺
measurement in infected cells and no experiment testing restoration after a
Thoeris effector has fired [`10.64898/2026.05.28.727677`]. Encoding a node
acting on NAD⁺ state downstream of the effector would therefore assert something
no source demonstrates. The arm was dropped, reducing the model from seven free
inputs to six and from 128 environments to 64. We state this explicitly rather
than present three arms as though four were never intended.

**Effector-directed interception is a perturbation, not an environment input.**
Of the characterised anti-Thoeris proteins, Tad3–Tad7 bind the ThsB sensor;
Tad8 binds a ThsA effector but is Type II and is excluded by scope
[`10.1016/j.cell.2024.12.035`]. No verified phage-encoded Type I ThsA-binding
inhibitor exists in the accessible literature. Effector-directed interception
exists only as engineered or chemical intervention — designed protein binders
[`10.1038/s41467-026-74301-8`] and small molecules
[`10.64898/2026.04.28.721336`] — so it is represented as a perturbation applied
by an experimenter, not as a phage genotype. This keeps the environment space to
phage genotypes and makes the effector interventions directly comparable with
every other perturbation in the scan.

Two internal inconsistencies found during curation are reported rather than
resolved, and no single quantitative figure is quoted for either: the first
detection of signal post-infection is given as 60 minutes in the results text
and 70 minutes in a figure legend of the same paper
[`10.1101/2021.01.06.425286`]; and the potency difference between the 1″–3′ and
1″–2′ isomers is described as about an order of magnitude in the main text and
as roughly 50–100-fold in an extended-data legend of the same paper
[`10.1038/s41586-022-05375-9`]. Only the qualitative ordering (1″–3′ ≫ 1″–2′) is
used.

## 3. Model structure

The model has **19 nodes and 19 edges**: 6 free inputs and 13 internal nodes,
arranged in six layers (input 6, sensor 2, signal 3, effector 3, metabolic 3,
output 2). Of the 19 edges, 14 are activating and 5 inhibiting; 13 are graded
high confidence, 3 medium and 3 low.

The six free inputs describe one phage genotype meeting one host:
`phage_infection`, two capsid-epitope alleles `capsid_epitope_B1` and
`capsid_epitope_B2`, and three phage counter-arms — `tad_sensor_blocker`,
`signal_sponge` and `signal_glycosidase`. Inputs are held constant within a run,
giving 2⁶ = **64 environments**, each with 2¹³ = **8,192 internal states**, for
524,288 states in total.

`phage_infection` gates both sensors: the capsid-epitope inputs describe a
property of the infecting phage and are vacuous without infection. The all-off
environment — the uninfected cell — is retained as a negative control that
should produce neither abort nor replication. The methodological precedent for
the perturbation framing enumerates 2⁹ − 1 input combinations, excluding the
empty set [`10.3390/biology12030376`]; here the empty set is meaningful, so all
64 are kept.

Update rules are defined in exactly one place, `model/rules.py`, and every rule
carries a comment naming the edge IDs from `edges.csv` that it implements, so
rules can be audited against the curated network line by line. No analysis script
defines a rule.

### 3.1 The four design commitments

**(a) Counter-arms intercept at distinct points.** The three phage arms act at
two distinct targets: `tad_sensor_blocker` inhibits `signal_synthesised` (E06),
while `signal_sponge` (E08) and `signal_glycosidase` (E09) both inhibit
`signal_available`. Separating synthesis from availability is what allows
sensor-directed and signal-directed interception to act at genuinely different
points rather than collapsing onto one edge. The consequence that sponge and
glycosidase are therefore topologically identical is stated as a limitation
below and is visible throughout the Results.

**(b) NAD⁺ is multi-level.** Three Boolean nodes encode **four ordered states**,
written as a single monotone ladder rather than as three independent bit rules:

| (`NAD_sufficient`, `NAD_depleted`, `NAD_past_no_return`) | level | meaning |
|---|---|---|
| (1, 0, 0) | L0 | sufficient — uninfected level |
| (0, 0, 0) | L1 | declining — NADase running, not yet depleted |
| (0, 1, 0) | L2 | depleted — NAD⁺ degraded, still recoverable |
| (0, 1, 1) | L3 | past the point of no return — **latched** |

With the NADase active the ladder descends one level per step, L0 → L1 → L2 → L3;
with it inactive the ladder recovers one level, L2 → L1 → L0; L3 is absorbing and
no rule can clear it. The ordering constraint `pnr → depl → ¬suff` is enforced by
construction: states violating it are mapped deterministically into the legal
subspace in one step, with precedence `past_no_return` > `depleted` >
`sufficient`. `model/rules.py` asserts exhaustively that every successor of every
one of the 8,192 states, in all 64 environments and both architectures, satisfies
the constraint, and that `NAD_past_no_return` is never cleared.

The latch is what makes the abort a commitment rather than a transient
perturbation, and it is created by a single edge, E16
(`NAD_depleted → NAD_past_no_return`). **E16 is the weakest-supported edge in the
model**, graded low confidence and marked in `nodes.csv` as a modelling choice
rather than a curated finding: no study demonstrates a discrete point of no
return or measures recovery from partial depletion. Gradual rather than
instantaneous recovery is likewise a declared choice, symmetric with depletion,
chosen as the least arbitrary option available.

We note for the record that the original justification for multi-level NAD⁺ —
that it gives a regeneration arm something to race against — is void, because
that arm was dropped (§2). The encoding is retained on two independent grounds:
a single Boolean NAD⁺ node cannot express the ordering at all, and
irreversibility is the property that distinguishes an abortive commitment from a
recoverable dip.

**(c) The activation threshold is its own node.** ThsA activation is
switch-like and highly cooperative in signal concentration
[`10.1038/s41586-024-07092-x`]. `signal_above_threshold` exists as a separate
node precisely so the perturbation scan can move the threshold: forcing it ON
corresponds to lowering the threshold so it is always crossed, forcing it OFF to
raising it so it never is. A Boolean model cannot reproduce a quantitative
Hill-like response. What it represents is that crossing is a **separate step the
system must traverse**. The measured cooperativity is evidence for the node's
existence, not something the model reproduces, and we report it as such. This
quantity rests on a single study in a single organism; a later study extends
filamentation to two further species but does not report cooperativity or a
threshold in those terms [`10.64898/2026.03.01.708072`].

**(d) The sensor layer is combinatorial, and is built two ways.** The literature
does not settle the sensor architecture — three organisms show three
architectures (§3.2) — so both are implemented and every result is reported for
both.

### 3.2 The two sensor architectures

Natural Type I loci carry multiple *thsB* genes sharing one ThsA, and the
accessible evidence points in incompatible directions:

| System | Architecture | Evidence |
|---|---|---|
| *B. dafuensis* FJAT-25496 [`10.1101/2021.01.06.425286`] | parallel, OR-like: two TIR paralogs with complementary, non-overlapping phage specificities, each sufficient with the effector against its own subset | defence phenotype across four phages |
| *S. aureus* Sau-Thoeris [`10.1038/s41564-025-02150-0`] | hierarchical, AND-like: paralog 1 recognises capsid and recruits paralog 2, which supplies cyclase activity; neither alone suffices | operon constructs, point mutants, pull-downs |
| *S. equi* Seq-Thoeris [`10.1038/s41564-025-02150-0`] | single effective sensor | point mutants, plaque assays |

The roles of the two paralogs are not merely different between the first two
systems; they are reversed with respect to which one is catalytic. Rather than
choose, we built both and report both. Neither is presented as the biology.

**The two architectures differ in exactly one rule.** Everything downstream of
the sensor layer is identical.

```
parallel_OR        ThsB2_active       = phage_infection and capsid_epitope_B2
                   signal_synthesised = (ThsB1_active or ThsB2_active)
                                        and not tad_sensor_blocker

hierarchical_AND   ThsB2_active       = ThsB1_active
                   signal_synthesised = (ThsB1_active and ThsB2_active)
                                        and not tad_sensor_blocker
```

Under `hierarchical_AND`, paralog 2 is recruited by paralog 1 and carries no
specificity of its own, so `capsid_epitope_B2` is inert. This is a faithful and
reportable consequence of the architecture, not an oversight.

### 3.3 Declarative mirror and SBML export

`SYMBOLIC_RULES` is a declarative statement of the same rules, used for the
SBML-qual export and for human audit. It is not a second implementation:
`verify_symbolic_rules()` checks it against the executable rules over all 8,192
states × 64 environments × 2 architectures, so the two cannot silently diverge,
and the export aborts if they do. The model is exported as one SBML-qual file per
architecture (19 qualitative species, 13 transitions each), re-parsed after
writing as a round-trip check.

## 4. Analysis

All attractor computation is **exact and exhaustive** over the 8,192-state
internal space of each environment. Nothing is sampled where it can be
enumerated. Attractor machinery is kept in `model/engine.py`, which contains no
biology and no rules.

**Synchronous attractors.** The synchronous map is a function, so every
trajectory enters a cycle after a finite tail. Composing the map with itself 13
times yields f^8192, whose image is exactly the set of states lying on cycles;
cycles are then walked out directly and basin sizes obtained by counting which
cycle each state lands in.

**Asynchronous attractors.** These are the terminal strongly connected
components of the asynchronous state transition graph, in which an edge
s → s^(1<<i) exists iff node i would change value in state s. Fixed points are
the states with no outgoing edge. If every state can reach some fixed point then
no cyclic terminal SCC can exist — a state inside one could never leave it, so
could never reach a fixed point — and the fixed points are the complete
attractor set. Otherwise any cyclic terminal SCC lies entirely within the set of
states that cannot reach a fixed point, which is closed under successors, and
Tarjan's algorithm on that induced subgraph finds them. Basins are computed by
backward fixpoint iteration; states able to reach more than one attractor are
genuinely bistable under asynchronous updating and are reported as such.

**Asynchronous analysis leads.** Synchronous updating imposes a biologically
unmotivated global clock and is known to generate spurious oscillations in
models with chained steps, which this cascade is. We therefore lead with the
asynchronous results and report the synchronous ones alongside as a check on
whether the updating scheme is doing any work. Agreement between the two is
reported in `scheme_disagreements.csv`.

**Stochastic occupancy.** Random-order asynchronous simulation is used where
occupancy is wanted: at each step every live trajectory picks one node uniformly
at random and updates it if its value would change, and is absorbed on entering
an attractor. Three initial-state ensembles are reported because they answer
different questions:

- **`resting`** — a single canonical uninfected cell: NAD⁺ sufficient, the entire
  Thoeris cascade off. This is the biologically correct starting point for "a
  normal cell meets a phage", and **it is the basis on which flips are
  evaluated.**
- **`metabolic`** — resting cells differing only in NAD⁺ level (L0 or L1),
  varying the one thing that plausibly differs between individual uninfected
  cells while leaving the defence system where it actually sits before
  infection: off. Reported as a robustness check on `resting`.
- **`mixed`** — **diagnostic only, and never used for flips.** Cascade nodes are
  drawn uniformly at random, so roughly half these states begin with the NADase
  already running, which drives the ladder to the latch irrespective of
  environment; occupancy under this ensemble sits near 0.5–0.6 even for an
  *uninfected* cell. That is an artefact of the sampling, not a property of the
  system. It is retained because it quantifies one real thing — how much of the
  state space is already past the point where interception could still help —
  and it must not be read as a probability of aborting. An earlier draft of the
  analysis wrongly used this ensemble as the flip basis; we record the error
  because the resulting figures were superficially plausible.

## 5. Perturbations and the flip criterion

Each of the 13 internal nodes is forced to 0 (knockout) and to 1 (constitutive
activation) singly, then every pair of internal nodes in all four direction
combinations: 26 singles + 312 doubles = **338 perturbations per environment per
architecture**, and 338 × 64 × 2 = **43,264 cases**. Forcing is applied after the
rules, so every successor already satisfies the forcing and all attractors lie in
the consistent subspace.

The six free inputs are **not** perturbed. Forcing an input is identical to
moving to another environment, and all 64 are already enumerated, so perturbing
them would double-count the environment axis rather than add information.

**The flip criterion was fixed before the scan was run** (decision D6,
Checkpoint 1):

> A perturbation flips an environment if, without it, stochastic attractor
> occupancy of `abort_succeeds` from the resting cell is below *f* = 0.5, and
> with it that occupancy is at or above *f* = 0.5. The same *f* is used for every
> environment and both architectures.

*f* = 0.5 was fixed in advance and was not tuned afterwards. Checkpoint 1 fixed
*f* but did not name the ensemble; the ensemble was fixed as `resting` in
`02_stochastic.py` before the perturbation scan ran.

Occupancy from the resting cell is computed **exactly** wherever possible rather
than by sampling: the set of attractors reachable from the resting state is
enumerated on the asynchronous transition graph, and simulation is invoked only
where more than one outcome class is reachable — that is, only where the update
order genuinely decides. This is stricter than sampling, not looser. As reported
in the Results, on this ensemble that condition never arises, so occupancy is 0
or 1 in every environment and the criterion reduces in practice to a
deterministic change of outcome. We report that rather than conceal it.

Reverse flips — perturbations that break defence where it otherwise succeeds —
are recorded in the same scan and reported alongside.

### 5.1 Relationship to the methodological precedent

The flip framing is adapted from a Boolean model of macrophage repolarisation
[`10.3390/biology12030376`], which defines a flip relative to an input
combination and scans single and combined interventions for ones that reverse the
outcome. **The criterion is adapted, not inherited**, and the differences are
material:

- That model's readout is a **continuous polarisation index**, and a flip is a
  sign change of that index with magnitude above a cutoff. This model has **two
  discrete, mutually exclusive output nodes**, so a continuous index does not
  exist and a sign change is not definable; occupancy of one output crossing a
  fixed fraction replaces it.
- That model's flip is evaluated under **synchronous updating only**. This model
  leads with exhaustive asynchronous attractor analysis and uses stochastic
  occupancy under random-order asynchronous updating.
- That model excludes the empty input combination; here the uninfected cell is a
  meaningful negative control and is retained.

What is inherited is the framing — flip relative to an input combination,
single and combined interventions, interventions ranked by how many combinations
they flip. What is not inherited is the readout, the updating scheme or the
threshold's meaning.

## 6. Validation

Model predictions were compared against published experimental observations
assembled into a validation table of **40 rows** (20 per architecture) drawn from
**8 sources**. Each row records the observation, its source DOI, whether that
source was read in full, the organism and system the result was shown in, the
model input setting and any forcing, the predicted outcome and NAD⁺ level, the
observed outcome, and a verdict.

The primary target is a genuinely combinatorial sensor-layer dataset:
effector + paralog 1, effector + paralog 2, and effector + both paralogs, each
challenged against four phages with a crossed specificity pattern
[`10.1101/2021.01.06.425286`], supplemented by combinatorial operon and
point-mutant data across seven phages in two organisms
[`10.1038/s41564-025-02150-0`]. These are combinatorial rather than single-mutant
datasets, and they test the combinatorial sensor design directly.

**No model rule was changed in response to any validation outcome.** Mismatches
are reported as results. A hybrid sensor rule reconciling both datasets at once
was considered and rejected: it would fit the model to its own validation set.

## 7. Reproducibility

- Single source of truth for all rules: `model/rules.py`, which self-checks and
  exits non-zero on failure.
- Random seed `SEED = 20261207`, fixed in source; per-environment seeds are
  `SEED + env_code` and are written into `attractor_occupancy.csv`.
- 2,000 trajectories per environment, maximum 4,000 steps, both recorded in the
  output. Unabsorbed trajectories are reported and are zero.
- Dependencies pinned exactly (`requirements.txt`): numpy 2.5.3, pandas 3.0.5,
  matplotlib 3.11.2, networkx 3.7. There is no GINsim, MaBoSS, CellNOpt or
  pyboolnet dependency and the model does not fall back to one.
- All CSV and SBML output is written with explicit `\n` line terminators, so a
  clean checkout reproduces the data files **byte-identically on any platform**.
  This was verified by running the full pipeline on a different operating system
  from the one the shipped results were produced on and comparing bytes. Figure
  rasterisation depends on available fonts and is not byte-reproducible across
  platforms; the claim is made for data files only.

Code, the curated network, the validation table, the full ranked perturbation
table and both SBML-qual exports are provided as supplementary material.
