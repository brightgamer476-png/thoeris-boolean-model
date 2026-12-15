# Project handover — Phases 4 to 7 complete

15 December 2026. Written at the end of the run that took the project from the
end of Phase 3 to four finished outputs.

---

## 1. What exists now

**Repository:** <https://github.com/brightgamer476-png/thoeris-boolean-model> (public)

| Deliverable | Where | State |
|---|---|---|
| Course deliverable | the repository as a whole | Submittable |
| Manuscript | `manuscript/` | Methods and Results drafted in full; Introduction and Discussion annotated outlines |
| Figures | `results/figures/` | Four publication figures, vector PDF + 300 dpi PNG |
| Presentation | <https://claude.ai/artifact/Qmp4twCgDYKV1EKe4PD515> | 16 slides with speaker notes; `talk/README.md` has the timing plan |
| Showcase page | <https://claude.ai/artifact/5ZvDGKFvSBGUVnhsPDhxmJ> | Live; the front door — one question per section, each answered by the model running in the page |
| Web app (explorer) | <https://claude.ai/artifact/2vbQSfXUt4smC4FiAVuL2t> | Live; source in `app/`, Vercel-ready |

Both artifacts are **private to their owner** until shared from their page.

---

## 2. Phase 4 — the three open items, closed

### 4.1 The novelty claim — prior work found, framing changed

Full record and search log: `phase4/novelty_search.md`.

The inherited positioning (*logical models in this field are population-level,
the single-cell niche is open*) is **false as worded**, and not only because of
the Styles citation problem recorded in Phase 1 as P6:

- **Arias et al. 2022** (`10.1038/s41467-022-35203-7`, Nat Commun 13:7412)
  models restriction–modification, abortive infection and CRISPR-Cas **inside
  individual infected cells**, explicitly including the suicide decision. The
  single-cell intracellular niche is occupied.
- But it is **kinetic**: explicit systems of differential equations. Verified by
  reading the full text — "Boolean" appears 0 times, "attractor" 0 times.
- **Ruklisa et al. 2019** (`10.1186/s12859-019-2909-z`) *is* intracellular and
  attractor-based, but models the phage's own lysis–lysogeny switch, not a host
  defence system. Cite it and distinguish it; a reviewer who knows the λ
  literature will raise it otherwise.
- No Boolean model of a bacterial abortive-infection decision was found, and
  **no computational model of Thoeris of any kind** across 60 indexed records.

**Approved reframing: an extension claim, not an absence claim.** Single-cell
modelling of anti-phage immunity exists and is kinetic; this work extends it to
a logical representation and applies it to an unmodelled system. Wording to
build from is in `phase4/novelty_search.md` §5. No "first" claim anywhere.

### 4.2 Garb et al. — opened, all claims confirmed

`phase4/garb_reopen.md`. The full text opened via PMC. All three claims
confirmed verbatim, including the pull-down. The system is unambiguously
Type I. Consequences:

- Conflict **C6 resolved**: PubMed gives 10 June 2026. Use that date.
- The `source_read_in_full` flag was changed from `NO` to yes for the two Garb
  rows, and the README limitation bullet removed.
- **The article number 7372 is confirmed** from Crossref (15 December 2026).
  Cite as Nat Commun 17(1):7372 (2026).

### 4.3 Scope justification — drafted

`phase4/scope_justification.md`, citing Englert et al. 2026
(`10.64898/2026.01.22.701046`), verified twice. A Type II system drives growth
arrest with no measurable NAD⁺ decrease by direct assay. Note the handoff's
version of that title contains a word ("system") the printed title does not.

---

## 3. Reproducibility — a real defect found and fixed

The shipped results reproduced **exactly** on a different operating system —
every headline number, all four validation mismatches — but **no CSV was
byte-identical**. Cause: the seven `to_csv` calls passed no `lineterminator`
and `ElementTree.write` opened in text mode, so both emitted platform-native
line endings. The README claimed byte-identical reruns, which was true only
within a platform family.

Fixed (team-approved): explicit `\n` terminators, and the SBML written through
a binary handle. **8 of the 9 data files are now byte-identical to the shipped
originals on Windows**; the ninth, `validation.csv`, differs in exactly the two
cells of the Garb flag change and nothing else — confirmed by a field-level
diff showing the `verdict` column identical throughout.

---

## 4. What was deliberately not done

Every one of these was considered and rejected on purpose.

- **The four validation mismatches were not fixed.** No rule was changed in
  response to any validation outcome.
- **No hybrid sensor architecture was built.** It would fit the model to its
  own validation set and destroy the only evidence that the architecture is
  organism-specific.
- **No claim that the model discovered that architectures differ.** The 2025
  source reports that. The model supplies the functional consequence.
- **No methodological-novelty claim.** The method is reused deliberately.
- **Styles 2021 is never cited for the novelty claim** — only for what it
  contains.
- **The isomer-resolved signal layer (§7.4) was not started.** It is a
  discussion paragraph and a future-work slide, as instructed.
- **No population dynamics, phage-therapy outcomes, or other defence systems.**

---

## 5. Open items for the team

1. **Decide whether to cite Aframian & Eldar 2023** in Introduction ¶1. It is
   paywalled and was never read by this project.
2. **Write Introduction and Discussion** from the annotated outlines. Those two
   sections need the authors' own framing.
3. **Archive to Zenodo for a DOI and deposit the SBML to BioModels**, as the
   plan requires.
4. **Fill in the presenter's name and date** on the deck's cover slide
   (`[Your name]`, `[Course / date]`).

*Resolved since first writing:* the Garb article number — 7372, confirmed from
Crossref on 15 December 2026.

---

## 6. Things that would be easy to break

- **Do not hand-edit `app/rules.generated.js`.** It is generated from
  `model/rules.py` and verified against it over 1,048,576 state transitions. If
  someone edits it directly, the page and the paper can silently diverge —
  which is the exact failure the architecture was designed to prevent.
- **Do not remove the honesty elements from the app** if you edit it: the
  model disclaimer, the preprint flag, the per-claim sources, the visible
  validation mismatches, and the degeneracy banner that fires when sponge and
  glycosidase are toggled differently. Without that banner the degeneracy
  reads as a bug.
- **Do not regenerate figures with a different palette** without re-running the
  colour-vision validator. Two obvious-looking palettes were rejected during
  this work: green/red for match-versus-mismatch failed at CVD ΔE 4.0, and
  blue/orange/red failed the normal-vision floor. Both are recorded in the
  docstring of `src/07_figures_publication.py`.
- **`curation_notes.md` is a dated record of the 6 December session.** It was
  deliberately left unedited even where later work superseded it. Do not
  rewrite history there; add to `phase4/` instead.

---

## 7. Verification state at handover

- `model/rules.py` self-check: passes every assertion.
- All ten pipeline scripts exit 0.
- Generated JavaScript vs Python model: **1,048,576 / 1,048,576 successors
  identical**.
- Every numeric claim in `manuscript/results.md`: **123 / 123 programmatic
  checks pass** against `results/`.
- Data files reproduce byte-identically across operating systems.
