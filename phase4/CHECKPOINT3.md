# Checkpoint 3 — status and pending decisions

14 December 2026.

Companion files: `novelty_search.md` (§4.1), `garb_reopen.md` (§4.2),
`scope_justification.md` (§4.3).

---

## 1. Reproducibility — passed on content, with a caveat worth fixing

Environment: Python 3.12.10 on Windows 11, fresh virtualenv, `requirements.txt`
installed at the exact pinned versions (numpy 2.5.3, pandas 3.0.5,
matplotlib 3.11.2, networkx 3.7).

All seven scripts ran in order and exited 0. `model/rules.py` self-check passed
every assertion. Every headline number reproduced exactly:

| Quantity | Handoff | Reproduced |
|---|---|---|
| Defended environments, parallel_OR | 3/32 | 3/32 |
| Defended environments, hierarchical_AND | 2/32 | 2/32 |
| `signal_synthesised=ON` rescues | 5 / 6 | 5 / 6 |
| `signal_available=ON` and below rescue | 29 / 30 | 29 / 30 |
| Validation, parallel_OR | 17 match, 1 mismatch | 17 match, 1 mismatch |
| Validation, hierarchical_AND | 15 match, 3 mismatches | 15 match, 3 mismatches |
| Non-deterministic resting environments | 0 | 0 |
| Cyclic attractors | 0 | 0 |

The four mismatches are the four expected ones, unchanged and untouched.

### The CSVs were NOT byte-identical — cause found, and it is benign

Every CSV and both SBML files differed from the shipped copies. The cause is
**line endings only**:

- shipped files: LF (0 carriage returns), written on a POSIX system
- Windows rerun: CRLF (e.g. 41 CRs in `validation.csv`, 503 in `attractors.csv`,
  504 in the SBML)

After normalising CRLF → LF, **all nine data files are byte-identical.** No
numeric value, row, ordering or string differs anywhere.

Mechanism: the seven `df.to_csv(path)` calls pass no `lineterminator`, and
`ElementTree.write(path)` opens in text mode, so both emit platform-native line
endings. Nothing about the model, the seed or the pinned versions is involved.

The figures also differ (~8–10% smaller PNGs), consistent with font rendering on
a different OS. They are being rebuilt at publication quality in Phase 5 anyway,
so this was not investigated further.

**The repository has been restored to its delivered state** — all 13 files in
`results/` are byte-for-byte as shipped. The Windows rerun is archived outside
the project for comparison.

### Why this matters beyond housekeeping

`README.md` claims "a clean checkout reproduces identical output", and the
Methods section planned for Phase 5 is to claim "byte-identical reruns". **That
claim is currently true only within a platform family.** A reviewer or a marker
who reruns this on Windows will see every output file differ, exactly as I did.

### RESOLVED — fix applied 15 December 2026 (team approved)

`lineterminator="\n"` was added to all seven `to_csv` calls, and
`src/05_export_sbml.py` now writes through a binary file handle
(`open(path, "wb")`) instead of passing a path to `ElementTree.write`, which
would otherwise open it in text mode. The binary handle was chosen over
`newline="\n"` on a text handle because a text handle requires
`encoding="unicode"`, which would have altered the XML declaration and changed
the file's content rather than only its line endings.

The whole pipeline was re-run on Windows afterwards. Result:

**8 of the 9 data files are now byte-identical to the shipped LF originals**
(`attractors.csv`, `attractor_summary.csv`, `scheme_disagreements.csv`,
`attractor_occupancy.csv`, `perturbation_by_environment.csv`,
`perturbations_ranked.csv`, and both SBML files). The ninth, `validation.csv`,
differs in exactly the two cells of the Garb flag change described in §3 — and
in nothing else.

The README's "a clean checkout reproduces identical output" is now true as
written, on any platform, and the Phase 5 Methods may claim byte-identical
reruns without qualification.

Figures still differ between platforms (font rendering). They are being rebuilt
at publication quality in Phase 5, so this is not worth chasing; the Methods
should claim byte-identical reruns for *data files*, not for the PNGs.

---

## 2. Novelty claim — prior work found, framing must change

**Full detail in `novelty_search.md`. This is the item that needs discussion
before any Introduction is written, per the handoff's own instruction.**

Short version:

- The inherited claim — *existing logical models operate at the population level,
  leaving the single-cell intracellular niche open* — is **false as worded**, and
  not only because of the Styles citation problem already recorded as P6.
- **Arias et al. 2022** (Nat Commun 13:7412) models restriction–modification,
  abortive infection and CRISPR-Cas **inside individual infected cells**, and
  explicitly treats the infected cell's decision to commit suicide. The
  single-cell intracellular niche is occupied.
- **But Arias is kinetic**, not logical: explicit systems of differential
  equations with rate constants. Verified by reading the full text — the word
  "Boolean" appears 0 times and "attractor" 0 times.
- **Ruklisa et al. 2019** is intracellular, attractor-based and phage–bacteria,
  but models the **phage's own** lysis–lysogeny switch, not a host defence system.
- **No Boolean/logical model of a bacterial abortive-infection decision was
  found**, and **no computational model of Thoeris of any kind was found** across
  60 indexed Thoeris records.

**Proposed reframing: an extension claim, not an absence claim.** Single-cell
modelling of anti-phage immunity exists and is kinetic; this work extends it to a
logical representation and applies it to an unmodelled system. Draft wording is
in `novelty_search.md` §5.

### RESOLVED — reframing APPROVED by the team, 15 December 2026

The extension framing is accepted. The Introduction is to be written against the
wording in `novelty_search.md` §5: no "first" claim anywhere; Arias 2022 and
Ruklisa 2019 cited and distinguished; `10.3389/fmicb.2021.724767` cited only for
what it actually contains.

---

## 3. Garb et al. — opened, both claims confirmed

Full detail in `garb_reopen.md`. The full text opened via PMC this time. Both
claims are confirmed verbatim, plus the pull-down/direct-ThsA-binding claim. The
system is unambiguously Type I.

Three consequences:

- Conflict **C6 is resolved**: PubMed gives 10 June 2026. Use it.
- **The article number 7372 is confirmed** (15 December 2026, Crossref
  `article-number` field; PubMed carries no page or article-number field, which
  is why it could not be checked there). Cite as Nat Commun 17(1):7372 (2026).
- The `source_read_in_full` flag must change from `NO` to yes for two rows of
  `validation.csv`, and the matching README limitation bullet must go.

### RESOLVED — flag updated 15 December 2026 (team approved)

Applied together with the line-ending fix in a single clean re-run. Verified by
field-level diff: exactly 2 cells changed, both `source_read_in_full`; the
`verdict` column and all nine other columns identical; validation counts
unchanged at 17/1 and 15/3. See `garb_reopen.md` for the verification detail.

The README limitation bullet asserting this source could not be opened has been
removed. The article number 7372 has since been confirmed from Crossref — see
§3 above. Nothing on this source remains outstanding.

---

## 4. Scope justification — drafted

Full paragraph in `scope_justification.md`, citing Englert et al. 2026
(`10.64898/2026.01.22.701046`), read this session and verified twice. A Type II
Thoeris system drives growth arrest with **no measurable NAD⁺ decrease** by
direct assay, which is the evidence that NAD⁺-depletion logic is Type I-specific.

Two notes: the handoff's version of that title contains a word ("system") that
the printed title does not; and the drafted paragraph is written so the scope
argument does not actually depend on an unreviewed preprint being correct.

---

## 5. Not started

Phase 5 (manuscript), Phase 6 (talk), Phase 7 (app). No manuscript prose has been
written, per the Checkpoint 3 instruction to stop and discuss the reframing first.

The four validation mismatches have not been touched, no hybrid sensor
architecture has been built, and no rule has been changed.
