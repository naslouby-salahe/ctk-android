# PLAN — CTK-Android LaTeX → DOCX migration (IGI Global book chapter)
Authority: latex/main.pdf (visible content) + latex/*.tex (structure). Source tree is read-only (SOURCE_MANIFEST.json, SHA-256, 510 files incl. figures & humanization).
Pipeline: ltx_ir.py (own LaTeX parser → ir.json) → render_cites.py (biblatex-apa, same engine as manuscript → citation + reference text) → math_omml.py (pandoc TeX→OMML) → build_docx.py (python-docx + raw OOXML) → finalize_docx.py (strip template residue) → Word render (host MS Word 16.0, PDF) .
Phases: A requirements · B baseline · C build · D formatting · E figures/tables/equations · F references · G fidelity (G1 pandoc-independent, G2 PDF-vs-PDF, G3 numbers, G4 inventory) · H three visual audits · I three compliance audits · J integrity.
## Acceptance criteria (from task §16)
1 DOCX at chapter/CTK-Android_Chapter.docx · 2 latex tree unchanged (manifest) · 3 zero unauthorised text changes / zero unexplained discrepancies · 4 numbers, math, citations, references, reference metadata preserved · 5 figures present+readable, 9 TIFFs in figures_submission · 6 tables native/editable (8) · 7 equations native OMML (4 display + inline) · 8 ≥3 full visual audits (every page) · 9 ≥3 compliance audits · 10 Word opens without repair · 11 all evidence bound to final DOCX sha256 · 12 author-dependent items reported, not hidden.
## Decisions
- IGI silent on font/margins/spacing → APA 7 defaults (TNR 12, 1 in, double, 0.5 in indent, page no. top right). Tables/notes/captions single-spaced 10–12 pt.
- Caption format `Figure N. Title` / `Table N. Title` (IGI image guide) — adds the period only.
- Equations: native Word OMML, number after tab at right (IGI math guide 2025 accepts Word Equation Tools). MathType objects cannot be produced here → reported.
- Align block (eq. 2–4) becomes three numbered display equations (alignment at "=" not preserved: formatting difference).
- Author block kept as in source (protected content); flagged for double-anonymised review.
- Citations/references rendered by biblatex-apa (the manuscript's own APA 7 engine) from references.bib — no generative step.
