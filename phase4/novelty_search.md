# Phase 4.1 — novelty-claim literature search

Search session date: 14 December 2026.

Every identifier in this file was read off a record retrieved during this session
(PubMed E-utilities via the `pubmed` MCP server, PMC full text, the bioRxiv API,
and the Consensus index), or copied verbatim from `phase1/curation_notes.md` §1,
which is itself a verified register. Nothing is written from memory.

**Verdict: prior work exists. The novelty framing must change.** Details in §4.

---

## 1. The claim under test

The project's positioning as inherited from Phase 1–3:

> existing logical models in phage–bacteria research operate at the population
> level, leaving the single-cell intracellular niche open.

`curation_notes.md` §5 P6 already established that this claim **cannot be cited to**
`10.3389/fmicb.2021.724767` (Styles et al. 2021), because that review's "logical"
category means game-theoretic models, and one of its two logical examples is itself
intracellular. That finding is confirmed and unchanged. This search asked the
separate question: **is the claim true at all, whoever it is cited to?**

Answer: **no, not as worded.** A narrower claim is true and is proposed in §5.

---

## 2. What was searched

### 2.1 Consensus (semantic search over ~400M records)

| # | Query | Returned |
|---|---|---|
| C1 | `Boolean network model of bacterial anti-phage defence system` | 3 — all experimental/review biology (defence-system catalogues, synergy screens, single-cell RNA-seq of defence expression). **No modelling paper.** |
| C2 | `logical model of abortive infection bacterial immunity single cell decision` | 3 — Arias et al. 2022 (see §3.1); Lopatina et al. 2020 Abi review; Aframian & Eldar 2023 Abi review. **One modelling paper: Arias.** |

### 2.2 PubMed

| # | Query | Total hits | Relevant |
|---|---|---|---|
| P1 | `Boolean network AND bacteriophage` | 3 | 1 (Ruklisa 2019, §3.2). Other 2 are synthetic-biology circuit papers in yeast and *E. coli*, unrelated. |
| P2 | `Boolean model AND antiphage defense` | **0** | — |
| P3 | `Boolean AND (CRISPR OR toxin-antitoxin OR restriction-modification)` | 38 | 0 relevant. Hits are CRISPR-screen analytics, synthetic logic gates, and human-cell pathway models; none models a bacterial defence system as a logical regulatory network. |
| P4 | `(Boolean OR logical) AND attractor AND bacteria AND immunity` | 5 | 0 bacterial-defence. Hits are human immune-cell Boolean models (§3.3) and one plant immune GRN (§3.4). |
| P5 | `Thoeris AND (model OR modeling OR simulation OR network)` | 19 | **0 modelling papers.** All are experimental Thoeris biology; "model" matches "model organism"/"model system". |
| P6 | `Thoeris` (survey of the whole indexed literature) | 60 | **No computational/logical model of Thoeris of any kind.** |

### 2.3 Not searched / limitations of this search

- Searches were run against PubMed, PMC, bioRxiv and Consensus. **arXiv, bioRxiv
  full-text keyword search, Google Scholar and conference proceedings were not
  swept.** A Boolean model of a bacterial defence system published only as an
  arXiv or non-indexed preprint, or buried in a thesis, would not have been found.
- PubMed indexes biomedical literature; a purely methodological Boolean-network
  paper in a CS venue that used a bacterial defence system as a worked example
  could be missed.
- Consensus returned at most 3 results per query on the available plan, so its
  recall here is shallow; it was used to find *directions*, and PubMed to
  establish counts.

These limits are stated so the absence claim in §5 is bounded rather than absolute.

---

## 3. What was found

### 3.1 Arias et al. 2022 — the one that matters

> Arias CF, Acosta FJ, Bertocchini F, Herrero MA, Fernández-Arias C.
> *The coordination of anti-phage immunity mechanisms in bacterial cells.*
> Nature Communications 13(1):7412 (2022).
> DOI `10.1038/s41467-022-35203-7`, PMID 36456580, PMCID PMC9715693.
> Published 1 December 2022. Full text read this session (PMC).

This is **a single-cell, intracellular model of bacterial anti-phage immunity**,
covering restriction–modification, abortive infection and CRISPR-Cas, and it
explicitly addresses the decision of an individual infected cell to commit
suicide. From its abstract: it uses "simple mathematical models of immune
responses in individual bacterial cells", and "the decision of individual
infected cells to undergo suicidal cell death or to incorporate new phage
sequences into their immune memory would be determined by dynamic interactions
between the host's immune mechanisms and the phage DNA."

**Therefore the inherited claim — that the single-cell intracellular niche is
open — is false, and must not be written in any form.**

**But its method is continuous, not logical.** Verified by reading the full text:

- The models are explicit **systems of differential equations**. The paper states
  the nuclease response "can be modeled by the following system of differential
  equations", and gives second-order ODEs with rate constants
  (λ, μ, α, β, γ, δ, φ): e.g. `n''(t) = −λn(t) + μg(t)`, `g'(t) = αg(t) − βn(t)g(t)`.
- Keyword audit of the full text: **"Boolean" appears 0 times. "attractor"
  appears 0 times.** "differential equation" appears 3 times. The word "logical"
  appears only in ordinary prose ("the rationale for this approach"), never as a
  method label.
- There is no discrete state space, no attractor enumeration, no exhaustive
  perturbation scan.

So Arias et al. occupy the single-cell intracellular niche with a **kinetic**
model. The **logical** treatment of that niche is a different and, on this
search, unoccupied position.

### 3.2 Ruklisa et al. 2019 — logical, intracellular, phage–bacteria, but the phage's own switch

> Ruklisa D, Brazma A, Cerans K, Schlitt T, Viksna J.
> *Dynamics of gene regulatory networks and their dependence on network topology
> and quantitative parameters - the case of phage λ.*
> BMC Bioinformatics 20(1):296 (2019).
> DOI `10.1186/s12859-019-2909-z`, PMID 31151381, PMCID PMC6544977.
> Published 31 May 2019. Abstract read this session (PubMed record).

A **hybrid-system** model of the phage λ regulatory network — explicitly
positioned between Boolean networks and differential equations — that identifies
**attractors** and finds the two stable behaviours corresponding to lysis and
lysogeny, plus wild-type and modified variants of each.

This is the closest methodological neighbour found: intracellular, single-cell,
discrete-ish, attractor-based, phage–bacteria. **It is not a bacterial defence
system.** It models the *phage's* developmental decision (lysis vs lysogeny),
not a *host* immune commitment. It should be cited, and the distinction drawn
explicitly, because a reviewer who knows the λ literature will otherwise raise it.

### 3.3 Boolean models of immune signalling exist — in human cells

Found via P4, both from the same group, both using the scBONITA / discrete-state
approach to infer logic gates and perform attractor analysis on single-cell
RNA-seq:

- Palshikar MG, Palli R, Tyrell A, Maggirwar S, Schifitto G, Singh MV, Thakar J.
  *Executable models of immune signaling pathways in HIV-associated
  atherosclerosis.* NPJ Systems Biology and Applications 8(1):35 (2022).
  DOI `10.1038/s41540-022-00246-5`, PMID 36131068.
- Kassis G, Palshikar MG, Hilchey SP, Zand MS, Thakar J. *Discrete-state models
  identify pathway specific B cell states across diseases and infections at
  single-cell resolution.* Journal of Theoretical Biology 583:111769 (2024).
  DOI `10.1016/j.jtbi.2024.111769`, PMID 38423206.

Relevant only as precedent that **Boolean/discrete models of immune decisions at
single-cell resolution are an established genre**. Neither concerns bacteria.

### 3.4 A Boolean model of an immune/defence response — in a plant

> Timmermann T, González B, Ruz GA. *Reconstruction of a gene regulatory network
> of the induced systemic resistance defense response in Arabidopsis using
> boolean networks.* BMC Bioinformatics 21(1):142 (2020).
> DOI `10.1186/s12859-020-3472-3`, PMID 32293239, PMCID PMC7157984.

Threshold Boolean networks inferred for a plant defence response, with attractor
analysis and a structural-robustness study. Again: established genre, different
kingdom, not an anti-phage system.

### 3.5 Thoeris specifically

**No computational model of Thoeris of any kind was found** (P5, P6; 60 indexed
Thoeris records surveyed). The system itself is unmodelled, which is the
project's actual novelty and is unaffected by everything above.

---

## 4. Consequence for the framing

The inherited positioning fails on its own terms, independently of the Styles
citation problem already recorded as P6:

| Inherited claim | Status |
|---|---|
| "logical models in phage–bacteria research operate at the population level" | **False.** Ruklisa et al. 2019 is intracellular and attractor-based. |
| "the single-cell intracellular niche is open" | **False.** Arias et al. 2022 occupies it, for anti-phage immunity specifically, including the Abi suicide decision. |
| "no Boolean/logical model of a bacterial abortive-infection decision" | **Supported, within the search limits in §2.3.** |
| "Thoeris has not been modelled" | **Supported.** No model of any kind found. |

Per the handoff's instruction — *"If prior work exists, the framing changes and
you must say so… Reposition as 'extends X to Thoeris' rather than 'first'"* — the
positioning should become an **extension claim**, not an absence claim:

> Single-cell intracellular modelling of bacterial anti-phage immunity already
> exists, and it is kinetic. This work extends it to a logical representation,
> and applies it to a system that has not been modelled at all.

This is a weaker headline and a stronger paper. It also gives the Introduction a
real citation to build on instead of a negative.

---

## 5. Proposed wording (for team approval — not yet written into the manuscript)

Replacing the inherited claim. Every clause below is supported by a source read
this session:

> Modelling of phage–bacteria interactions has largely addressed population and
> evolutionary scales. Within-cell treatments exist: Arias et al. modelled the
> coordination of restriction–modification, abortive infection and CRISPR-Cas
> inside individual infected cells, including the decision to commit suicide,
> using systems of differential equations [Arias 2022]. Logical and attractor-based
> treatments of intracellular phage–bacteria decision-making also exist, but have
> addressed the phage's own lysis–lysogeny switch rather than a host defence
> system [Ruklisa 2019]; and the models catalogued as "logical" in a widely cited
> review of phage–bacteria modelling are game-theoretic rather than Boolean
> regulatory models [Styles 2021]. We are not aware of a Boolean logical model of
> a bacterial abortive-infection commitment, and we found no computational model
> of Thoeris of any type. This work therefore extends single-cell modelling of
> anti-phage immunity from a kinetic to a logical representation, and applies it
> to an unmodelled system.

Notes on this wording:

- It makes **no "first" claim**.
- The absence clause is explicitly "we are not aware of", in the project's own
  voice, bounded by the search limits in §2.3 — per handoff §4.1 step 3.
- `10.3389/fmicb.2021.724767` is cited **only** for what it actually contains (its
  logical category is game-theoretic), never for the novelty claim itself.
- The reason to prefer a logical model over the existing kinetic one belongs in
  the Introduction's argument, not here: the Thoeris cascade is a chain of
  discrete commitment steps with an irreversible latch, and the question asked —
  *which rescue works against which counter-arm* — is a question about logic and
  interception order rather than about rates.

---

## 6. Reference register additions

Verified this session; to be added to the project bibliography if the reframing
is accepted.

| Key | Citation | Verified how |
|---|---|---|
| `10.1038/s41467-022-35203-7` | Arias CF, Acosta FJ, Bertocchini F, Herrero MA, Fernández-Arias C. *The coordination of anti-phage immunity mechanisms in bacterial cells.* Nat Commun 13(1):7412 (2022). PMID 36456580, PMCID PMC9715693 | PubMed record + PMC full text read |
| `10.1186/s12859-019-2909-z` | Ruklisa D, Brazma A, Cerans K, Schlitt T, Viksna J. *Dynamics of gene regulatory networks and their dependence on network topology and quantitative parameters - the case of phage λ.* BMC Bioinformatics 20(1):296 (2019). PMID 31151381, PMCID PMC6544977 | PubMed record read |
| `10.1186/s12859-020-3472-3` | Timmermann T, González B, Ruz GA. *Reconstruction of a gene regulatory network of the induced systemic resistance defense response in Arabidopsis using boolean networks.* BMC Bioinformatics 21(1):142 (2020). PMID 32293239, PMCID PMC7157984 | PubMed record read |
| `10.1038/s41540-022-00246-5` | Palshikar MG, Palli R, Tyrell A, Maggirwar S, Schifitto G, Singh MV, Thakar J. *Executable models of immune signaling pathways in HIV-associated atherosclerosis.* NPJ Syst Biol Appl 8(1):35 (2022). PMID 36131068 | PubMed record read |
| `10.1016/j.jtbi.2024.111769` | Kassis G, Palshikar MG, Hilchey SP, Zand MS, Thakar J. *Discrete-state models identify pathway specific B cell states across diseases and infections at single-cell resolution.* J Theor Biol 583:111769 (2024). PMID 38423206 | PubMed record read |

Optional, depending on how much precedent the Introduction wants to carry:
3.3 and 3.4 may be cited together in a single clause, or dropped entirely. 3.1
and 3.2 are not optional — those two must appear.
