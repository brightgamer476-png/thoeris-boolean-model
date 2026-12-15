# Phase 4.3 — scope justification for the Methods

Drafted 14 December 2026, from a source read in this session.

## Source

> Englert F, Dmytrenko O, Beisel C. *A type II Thoeris anti-phage defense enacts
> growth arrest independent of NAD depletion.* bioRxiv, posted 22 January 2026.
> DOI `10.64898/2026.01.22.701046`. Version 1, category microbiology, licence
> cc_no. **Preprint — not peer reviewed.** No published journal version at the
> time of retrieval (`published_doi: NA`).

Verified twice, independently: the bioRxiv API record (title, author list, date,
DOI, full abstract) and the article page itself (abstract, introduction and
results read verbatim; discussion and methods were truncated and were **not**
read).

**Correction to the handoff.** The handoff gives the title as "A type II Thoeris
anti-phage defense **system** enacts growth arrest independent of NAD depletion".
The printed title contains no "system": it is *"A type II Thoeris anti-phage
defense enacts growth arrest independent of NAD depletion"*. Cite the printed form.

## Relation to hard constraint 1

Hard constraint 1 forbids a Type II finding entering the model, paper, talk or
app. This citation is used **only to fix the boundary of the model's scope** — it
is the evidence that the boundary is real. No Type II mechanism, node, edge or
parameter enters the model. The Macro-domain effector, the histidine-linked
signal and the growth-arrest phenotype are named below solely to say what the
model is *not* about.

---

## Draft paragraph for the Methods

> **Scope.** The model represents Type I Thoeris only. In Type I, the effector
> ThsA carries a sirtuin (SIR2) domain together with an SMF/DprA-LOG (SLOG)
> ligand-binding domain, is activated by the 1″–3′ isomer of cyclic ADP-ribose
> (3′cADPR) produced by a TIR-domain ThsB sensor, and kills the infected cell by
> cleaving NAD⁺. The terminal commitment step of this model — an ordered,
> latching descent of NAD⁺ through four states — is therefore a Type I-specific
> mechanism rather than a general property of Thoeris, and the model must not be
> read as describing Thoeris as a whole. Type II ThsA instead carries a Macro
> domain and predicted transmembrane domains and responds to a distinct,
> histidine-linked ADP-ribose signal. That the difference is functional and not
> merely architectural was shown directly by Englert et al., who characterised a
> Type II system from *Escherichia coli* ATCC 25922: phage infection drove growth
> arrest, but direct measurement of cellular NAD⁺ by a colorimetric
> lactate-dehydrogenase cycling assay, sampled at several points across the
> infection cycle, detected no significant change, and standard markers of cell
> death and of membrane depolarisation were likewise absent. Their conclusion is
> that this system "does not involve cellular NAD⁺ depletion during phage
> defence, suggesting an alternate mode of antiviral activity". A model whose
> output layer is NAD⁺ depletion consequently cannot be generalised across
> Thoeris types, and we restrict it to Type I rather than silently assuming the
> Type I mechanism holds elsewhere. We note that this evidence is a single
> system reported in a preprint that has not been peer reviewed; the scope
> restriction it supports is, however, the conservative choice in either case,
> since it narrows rather than widens the model's claims.

---

## Notes for whoever edits this

- The last sentence is deliberate. The argument does not actually *depend* on the
  preprint being right: if Type II turned out to deplete NAD⁺ after all, a
  Type I-only scope would still be defensible. Saying so removes the only line of
  attack a reviewer has on this paragraph — that it leans on unreviewed work.
- `3′cADPR` and `1″–3′ gcADPR` are the same molecule; the Englert abstract uses
  "3'cADPR", the project's existing register uses "1″–3′ gcADPR". Pick one form
  for the manuscript and use it throughout. The draft above gives both once, then
  would use one.
- Do **not** add the Type II growth-arrest phenotype to the Discussion as a
  "future extension". It is out of scope by hard constraint 1, and the real
  extension is already identified (handoff §7.4, the isomer-resolved signal
  layer).
- The quoted sentence is reproduced from the Results section read this session.
  Re-verify it against the published version if this preprint is published before
  submission.
