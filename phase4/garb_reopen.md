# Phase 4.2 — Garb et al. 2026 re-opened

Retrieval date: 14 December 2026. **The full text opened.** It was read via PMC
(PMCID PMC13402655). Both claims that previously rested on publisher and PMC page
text are confirmed against the article itself.

## Record as verified this session

> Garb J, Adams DW, Yardeni EH, Blokesch M, Sorek R. *Synthetically designed
> anti-defense proteins overcome barriers to bacterial transformation and phage
> infection.* Nature Communications 17(1) (2026).
> DOI `10.1038/s41467-026-74301-8`, PMID 42270677, PMCID PMC13402655.

Author list, journal and DOI match `curation_notes.md` §1 exactly.

### Two discrepancies to resolve before submission

1. **Conflict C6 is resolved in favour of PubMed.** The PubMed record retrieved
   this session gives the publication date as **10 June 2026**
   (`publication_date` and `electronic_publication_date` both 2026-06-10). The
   27 July 2026 date from an institutional listing is not supported by the
   authoritative record. Use 10 June 2026.

2. **The article number 7372 is CONFIRMED** (resolved 15 December 2026). The
   PubMed record gives volume 17 and issue 1 but no page or article-number
   field, so it could not be checked there. The Crossref record for the DOI
   does carry it:

   | Crossref field | Value |
   |---|---|
   | `article-number` | **7372** |
   | `volume` | 17 |
   | `issue` | 1 |
   | `published` / `published-online` / `issued` | 2026-06-10 |
   | `container-title` | Nature Communications |
   | `ISSN` | 2041-1723 (electronic) |

   The author list in the Crossref record matches the register. The full
   citation is therefore safe to use:

   > Garb J, Adams DW, Yardeni EH, Blokesch M, Sorek R. *Synthetically designed
   > anti-defense proteins overcome barriers to bacterial transformation and
   > phage infection.* Nature Communications 17(1):7372 (2026).
   > DOI `10.1038/s41467-026-74301-8`, PMID 42270677, PMCID PMC13402655.

   One caveat for the record: the publisher page itself was **not** read — it
   returns a redirect to a login host — so the printed citation string was never
   seen. The article number rests on Crossref metadata, which is the
   authoritative registration record for it, not on the article's front matter.

## Claim verification

Both claims confirmed verbatim from the Results section.

| Claim | Status | Evidence |
|---|---|---|
| Thoeris reduces SBSphiJ plating efficiency by five orders of magnitude | **CONFIRMED** | "In *B. subtilis*, Thoeris reduces the plating efficiency of phage SBSphiJ by five orders of magnitude (Fig. 1e)." |
| Two of five designed binders abolished defence, restoring plating to roughly the undefended control | **CONFIRMED** | "This process identified five genes that inhibited Thoeris when co-expressed with it… Two of the five inhibitors were able to completely abolish Thoeris defense, generating plating efficiency comparable to the control strain in which Thoeris is absent (Fig. 1e)." |
| Pull-downs show direct ThsA interaction | **CONFIRMED** | "To verify that the synthetic proteins inhibit Thoeris by direct binding to ThsA, we tagged two of the synthetic proteins with a C-terminal Twin-Strep tag, and mixed lysates from cells expressing the tagged proteins with lysates from ThsA-expressing cells." Figure 1g legend: "Pulldown assays of anti-Thoeris (SLOG targeting) binders and the ThsA complex." |

### Type I scope confirmed

The system studied is unambiguously Type I by the project's own definition. From
the Introduction: "This system comprises two genes, ThsA and ThsB… ThsB senses
phage invasion and produces the signaling molecule 3'cADPR (also called 1"−3'
gcADPR), which binds the ThsA protein. Once activated by 3'cADPR, ThsA cleaves
the essential molecule NAD+ and depletes it from the infected cell." No hard
constraint 1 problem.

## Flag updated — APPLIED 15 December 2026

`src/06_validation.py` previously read:

```python
read="NO - full text would not open; metadata and results text only",
```

It now reads:

```python
read="yes (PMC full text, re-opened 14 Dec 2026)",
```

Applied with team approval, together with the line-ending fix, and the full
pipeline was re-run. Verified afterwards by a field-level diff of
`results/validation.csv` against the shipped copy:

- 41 rows × 11 columns in both; **exactly 2 cells differ**, both in
  `source_read_in_full` (rows 10 and 28 — the two Garb rows, one per
  architecture).
- The `verdict` column is **identical throughout**, as are `observation`,
  `source`, `organism_and_system`, `model_input_setting`,
  `model_predicted_outcome`, `observed_outcome`, `expected_model_outcome` and
  `deterministic`.
- Validation counts unchanged: parallel_OR 17 match / 1 mismatch / 2 untestable;
  hierarchical_AND 15 match / 3 mismatches / 2 untestable.

**The flag change is a provenance correction and carries no scientific change.**

The README limitation bullet "One source could not be opened in full
(`10.1038/s41467-026-74301-8`)" has been removed, since it is now false. The
Methods must **not** carry the caveat the handoff anticipated for the
flag-stays-`NO` case.

`curation_notes.md` §6 is deliberately left unedited: it is a dated record of
what happened during the 6 December curation session, and it already instructed
exactly the re-check performed here. Rewriting a curation log after the fact
would be worse than leaving it standing.

## One precision point for the Methods — not a model change

The designed binders **target the SLOG domain** (Fig. 1g: "anti-Thoeris (SLOG
targeting) binders"). The validation row models them by forcing
`ThsA_filament = 0`. The more literal mapping would be
`ThsA_SLOG_occupied = 0`.

This was checked rather than assumed. In the defended environment used by this
row, forcing any of `ThsA_SLOG_occupied`, `ThsA_filament` or
`ThsA_NADase_active` to 0 gives an identical prediction —
`phage_replicates`, NAD L0_sufficient — under **both** architectures, because
SLOG → filament → NADase is a linear chain with no branch. **The verdict of this
validation row does not depend on the choice.**

Recommendation: keep the existing forcing, and add one sentence to the Methods
noting that the binders are SLOG-directed and that the three effector nodes are
interchangeable for this test. That is more honest than silently mapping a
SLOG-binding reagent onto a filament node without comment, and it costs nothing.
No re-run is needed.
