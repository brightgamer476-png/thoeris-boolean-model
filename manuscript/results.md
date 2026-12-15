# Results

*Full draft, Phase 5. Every figure quoted here is reproduced from `results/` and
was re-checked against the regenerated output. Figure numbers refer to the
planned final set: Fig. 1 curated network, Fig. 2 outcome across environments,
Fig. 3 counter-arm specificity, Fig. 4 validation summary.*

---

## 1. A curated Type I Thoeris network with three interception points acting at two targets

Curation produced a network of **19 nodes and 19 edges** (Fig. 1). Six nodes are
free inputs and 13 are internal, arranged in six layers: input (6), sensor (2),
signal (3), effector (3), metabolic (3) and output (2). Fourteen edges are
activating and five inhibiting. Thirteen edges are graded high confidence, three
medium and three low.

The three phage counter-arms enter as inhibitory edges, and this is where the
model's central asymmetry originates:

| Edge | Counter-arm | Target | Confidence |
|---|---|---|---|
| E06 | `tad_sensor_blocker` | `signal_synthesised` | high |
| E08 | `signal_sponge` | `signal_available` | high |
| E09 | `signal_glycosidase` | `signal_available` | medium |

**Three arms, but only two targets.** The sensor blocker acts on signal
synthesis; the sponge and the glycosidase both act on signal availability, by
different biochemical mechanisms — sequestration versus cleavage — that a
Boolean model cannot distinguish. This is a limitation of the abstraction and
not a finding, and it propagates into every result below: **sponge and
glycosidase behave identically everywhere**, and no perturbation separates them.
The three-way asymmetry the project set out to characterise is, in this model,
genuinely two-way. We state this here rather than let it emerge as an apparent
discovery later.

The remaining two inhibitory edges are internal: E14
(`ThsA_NADase_active ⊣ NAD_sufficient`), the first rung of the NAD⁺ ladder, and
E18 (`abort_succeeds ⊣ phage_replicates`), which closes the output layer so the
two fates are mutually exclusive by construction.

## 2. The attractor inventory barely discriminates; the basins carry the signal

Attractors were computed exactly and exhaustively for all 64 environments under
both architectures, synchronously and asynchronously.

**There are no cyclic attractors anywhere.** Across all 64 environments and both
architectures, the count of cyclic attractors is zero under both updating
schemes. Every environment has one or two attractors, all of them fixed points:
125 attractors in total under `parallel_OR` and 126 under `hierarchical_AND`.

**Synchronous and asynchronous analyses agree completely.** The outcome classes
match in 64 of 64 environments under both architectures;
`scheme_disagreements.csv` is empty. The updating scheme does no work in this
model. Given that chained cascades are exactly where synchronous updating is
known to generate spurious oscillation, this agreement is worth reporting as a
negative control on the method rather than passing over.

**The inventory itself discriminates almost nothing.** `abort_succeeds` appears
among the reachable attractor classes of **all 64 environments** under both
architectures — including every uninfected one. The reason is structural rather
than biological: `NAD_past_no_return` is absorbing, so any state that already has
the NADase running is driven to the latch regardless of environment, and the
exhaustively enumerated state space contains many such states. Asking which
attractors *exist* in an environment therefore answers almost nothing about what
that environment does.

What discriminates is reachability from a biologically meaningful starting
state. Under asynchronous updating 61 of 64 environments are multistable under
`parallel_OR` and 62 of 64 under `hierarchical_AND`; the monostable remainder —
3 and 2 environments respectively — are precisely the environments in which
defence is guaranteed. All 32 uninfected environments resolve to the class pair
`abort_succeeds | no_infection_or_stalled`, confirming that the uninfected
negative control never replicates phage and never aborts from rest.

**This is why the analysis leads with occupancy from the resting cell rather
than with the attractor inventory**, and we report it rather than presenting the
inventory as though it were informative.

## 3. Any single counter-arm is sufficient to defeat defence

Starting from the resting cell — NAD⁺ sufficient, the Thoeris cascade wholly off
— abort occupancy takes only the values **0.0 and 1.0**, in every one of the 64
environments, under both architectures. No environment shows intermediate
occupancy.

This is itself a result: **from a resting cell the outcome is fully
deterministic, and the asynchronous update order never decides the fate.** The
race that decides whether the cell aborts is in the interception geometry, not
in the timing. The `metabolic` ensemble, which varies NAD⁺ level between
individual uninfected cells, agrees with `resting` in every environment. A model
that resolved *when* a counter-arm arrives relative to sensor firing would be a
different and more demanding model; this one does not, and the flip criterion
consequently reduces in practice to a deterministic change of outcome rather
than a probabilistic one.

Of the 32 infected environments, defence succeeds in **3 under `parallel_OR` and
2 under `hierarchical_AND`** (Fig. 2):

| Environment | Inputs | `parallel_OR` | `hierarchical_AND` |
|---|---|---|---|
| 3 | infection + B1 | defended | defended |
| 5 | infection + B2 | **defended** | **not defended** |
| 7 | infection + B1 + B2 | defended | defended |

Every one of these carries **no counter-arm at all**. Four infected environments
are counter-arm-free (those with infection and any combination of the two capsid
epitopes); of these, the one with no recognised epitope is never defended, since
no sensor engages. The other **28 infected environments each carry at least one
counter-arm, and not one of them is defended, under either architecture.**

So in this model a single counter-arm of any kind is sufficient to defeat Type I
Thoeris outright. There is no combination of host sensing that compensates for
the presence of an interceptor. This is a strong statement and it follows
directly from the wiring: all three arms lie upstream of a linear
signal → effector → NAD⁺ chain with no bypass, so cutting the chain anywhere
upstream stops it entirely.

**The single environment that distinguishes the two architectures is
environment 5**, infection with the second capsid epitope only. Under parallel
wiring, paralog 2 has its own specificity and engages, and the cell aborts.
Under hierarchical wiring, paralog 2 is recruited by paralog 1 and carries no
specificity of its own, so a phage presenting only the second epitope is invisible
and the cell dies. This is the functional content of the architecture question,
and §6 shows it is also where the model's validation failures sit.

## 4. The rescue profile is set by the interception point, not by intervention strength

The perturbation scan forced each of the 13 internal nodes ON and OFF singly and
in all pairs, across all 64 environments and both architectures: 43,264 cases.
**This is the central result** (Fig. 3).

Among the 26 single perturbations, 10 flip at least one environment under
`parallel_OR` and 9 under `hierarchical_AND`. They fall into three sharply
separated tiers:

| Perturbation | Environments flipped (parallel / hierarchical) | Arms rescued |
|---|---|---|
| `signal_available = ON` | 29 / 30 | all three |
| `signal_above_threshold = ON` | 29 / 30 | all three |
| `ThsA_SLOG_occupied = ON` | 29 / 30 | all three |
| `ThsA_filament = ON` | 29 / 30 | all three |
| `ThsA_NADase_active = ON` | 29 / 30 | all three |
| `NAD_past_no_return = ON` | 29 / 30 | all three |
| `abort_succeeds = ON` | 29 / 30 | all three |
| `signal_synthesised = ON` | **5 / 6** | **sensor blocker only** |
| `ThsB1_active = ON` | 1 / 2 | none |
| `ThsB2_active = ON` | **1 / 0** | none |

The tiers correspond exactly to position relative to the interception points.

**Anything at or below `signal_available` rescues everything.** Seven distinct
perturbations, spanning the signal pool, the threshold, all three effector steps
and both terminal NAD⁺ states, each flip 29 or 30 of the 32 infected
environments and rescue all three counter-arms. They are interchangeable because
they lie downstream of every interception point on an unbranched chain — once
the chain is forced on below the cut, where the cut was made no longer matters.

**Forcing signal synthesis rescues only the sensor blocker**, flipping 5 or 6
environments. This is the single arm-specific perturbation in the whole scan,
and its specificity is exactly what the wiring predicts: `signal_synthesised` sits
below E06 but above E08 and E09, so forcing it bypasses the sensor blocker while
leaving the sponge and the glycosidase free to act on the signal downstream.

**Pushing the sensors harder achieves almost nothing.** Forcing either sensor ON
flips at most 2 environments and rescues no counter-arm at all. The one
exception is instructive: `ThsB2_active = ON` flips 1 environment under parallel
wiring and **0 under hierarchical**, because under hierarchical wiring paralog 2
is downstream of paralog 1 and forcing it cannot substitute for the recognition
event that never happened.

**No knockout rescues anything, and the knockouts expose the architecture a
second time.** All 13 OFF perturbations flip zero environments. Thirteen single
perturbations instead produce *reverse* flips, breaking defence where it would
otherwise succeed: nine knockouts along the cascade from signal synthesis
downwards, the two restorative forcings `NAD_sufficient = ON` and
`phage_replicates = ON`, and the two sensor knockouts.

Under `hierarchical_AND`, every one of those thirteen breaks **both** defended
environments. Under `parallel_OR`, the first eleven break **all three** — but
knocking out either sensor breaks **only one**: `ThsB1_active = OFF` and
`ThsB2_active = OFF` each cost a single environment rather than three, because
under OR integration the surviving paralog still covers its own phage.

The redundancy that parallel wiring confers is therefore visible directly in the
loss-of-function data, and it is absent under hierarchical wiring, where
knocking out either paralog costs both defended environments because the two act
in series. This is the same functional difference that §3 shows in the baseline
environments and §6 shows in the validation failures, arriving by a third
independent route.

The practical reading is that **where an intervention acts matters far more than
how hard it pushes.** An intervention placed above the signal pool is
arm-specific and weak; one placed at or below it is universal and strong. For
designing an intervention against a phage whose counter-arm is unknown, the
model's recommendation is unambiguous: act at or below the signal pool.

## 5. No double perturbation achieves a specificity that a single does not

Of the 312 double perturbations, 125 flip at least one environment under
`parallel_OR` and 120 under `hierarchical_AND`. **None does better than the best
single.** The maximum number of environments flipped by any double is 29 under
parallel and 30 under hierarchical — identical to the maximum for singles.

Counter-arm-specific perturbations — those rescuing some but not all three arms
— number **8 under each architecture**: one single and seven doubles. Every one
of the seven arm-specific doubles, under both architectures, **contains
`signal_synthesised = ON`** (7 of 7 in each case). Their partner perturbation is
inert: forcing either sensor ON or OFF, forcing `NAD_depleted` ON,
`NAD_sufficient` OFF, or `phage_replicates` OFF, each added to
`signal_synthesised = ON`, flips exactly the same 5 or 6 environments as
`signal_synthesised = ON` alone.

**This is a clean negative result and we report it as one.** Combining
interventions buys nothing here — neither reach nor selectivity. The arm-specific
doubles are not genuinely combinatorial effects; they are the one arm-specific
single carrying a passenger. In a model where the cascade is an unbranched chain
with all interception upstream, that is the expected outcome, and finding it is a
check that the scan is measuring what it claims to.

This also bears on the sponge/glycosidase degeneracy. No perturbation, single or
double, distinguishes the two, because both inhibit the same node. The
counter-arm specificity columns for sponge and glycosidase are identical in every
row of the ranked table.

## 6. Validation: each architecture fails exactly the dataset supporting the other

Model predictions were compared against 40 rows of published observations (20
per architecture) drawn from 8 sources (Fig. 4).

| | match | mismatch | untestable |
|---|---|---|---|
| `parallel_OR` | **17** | **1** | 2 |
| `hierarchical_AND` | **15** | **3** | 2 |

The four mismatches are not scattered. They partition exactly along the
architecture question.

**`parallel_OR` fails one row**, from the staphylococcal system: with ThsB2
disabled, the model predicts the cell still aborts, whereas the experiment
observed that immunity to Φ80α-vir was disrupted
[`10.1038/s41564-025-02150-0`]. Under OR integration either paralog alone
suffices, so disabling one cannot abolish defence — but in Sau-Thoeris it does.

**`hierarchical_AND` fails three rows**, all from the *B. dafuensis*
combinatorial sensor dataset: effector + paralog 1 against a phage recognised by
paralog 1, effector + paralog 2 against a phage recognised by paralog 2, and
effector + both paralogs against a phage recognised by paralog 2. In each the
model predicts phage replication at NAD⁺ L0 while protection was observed
[`10.1101/2021.01.06.425286`]. Under AND integration neither paralog alone
suffices and the second carries no specificity, so single-paralog protection and
paralog-2-specific protection are both impossible — but in *B. dafuensis* they
occur.

**Each architecture fails precisely the dataset that supports the other, and
neither fails anything else.** No mismatch lies outside the sensor layer: every
row testing the signal layer, the effector cascade, the NAD⁺ ladder or the
counter-arms matches under both architectures.

We draw a careful conclusion from this. **The model did not discover that Type I
sensor architectures differ between organisms** — the staphylococcal study
reports that itself, and the conflict was recorded during curation before any
code was written. What the model adds is the **functional consequence** of the
difference, which is not stated in the source material: under parallel wiring a
second paralog provides genuine backup against capsid escape, so a phage that
escapes one sensor is still detected by the other; under hierarchical wiring it
provides none, because the second paralog has no specificity of its own, so a
phage that escapes the first sensor escapes the system entirely. That difference
is visible in exactly one environment of the 64 (§3) and in exactly one
perturbation of the 338 (§4), and it is what makes the architecture question
worth settling experimentally rather than a matter of annotation.

A hybrid sensor rule satisfying both datasets simultaneously was considered and
rejected. It would reconcile the mismatches by fitting the model to its own
validation set, and would destroy the only evidence the model offers that the
architecture is organism-specific rather than universal. **No rule was changed in
response to any validation outcome.**

**Two rows are untestable under both architectures**, and they are precisely the
two things the model deliberately does not represent: the switch-like
cooperativity of ThsA activation, which is quantitative and outside Boolean
scope, and post-effector NAD⁺ regeneration, the counter-arm dropped during
curation for want of cellular evidence. They are reported as untestable rather
than as passes.

---

## Verification note (for the team — delete before submission)

Every numeric claim in this draft was asserted programmatically against the
files in `results/` rather than transcribed by hand: 123 checks covering node
and edge counts, edge targets and confidence grades, attractor and cyclic-
attractor counts, scheme agreement, multistability, defended environment codes,
occupancy values, all 26 single perturbations per architecture, double-
perturbation counts and maxima, arm-specific composition, and every validation
tally. All 123 pass against the current `results/`.

One claim was corrected during that pass and is worth flagging to whoever edits
next. An earlier draft of §4 stated that knocking out any cascade step reverses
the outcome in all defended environments under both architectures. That is false
for the two sensor knockouts under `parallel_OR`, which cost one environment
each rather than three. The corrected text is in §4 and the asymmetry it exposes
is a genuine third line of evidence for the architecture difference, so the
error was worth catching rather than smoothing.

