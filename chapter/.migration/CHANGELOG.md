# CHANGELOG (migration & formatting only; no prose edits)
- 2026-12-12 Created .migration/, backed up original DOCX (sha256 aad7817e…); manifest of 510 source files.
- Verified latex/main.pdf == fresh isolated rebuild (33 pp, identical text).
- Built ir.json from LaTeX (182 blocks), rendered 50 citations + 31 references with biblatex-apa.
- build_docx.py: styles (TNR 12, double), headings L1/L2, native tables with booktabs rules, figures at 6.5 in, OMML equations, page-number header, metadata cleared.
- Defect fixed: \href{..}{\texttt{..}} left raw `\texttt{` in text (ltx_ir.py href text now parsed) — found by G1/G2.
- Word render pipeline (host MS Word via PowerShell COM) replaces unavailable LibreOffice Writer.
- TIFF export: 9 × 600 dpi RGB LZW from the original vector PDFs → chapter/figures_submission/Figure_N.tif.
- Visual audit 1 defects fixed: table column widths, float placement tuning (tune_floats.py), simple inline math typed as italic text (mathtext.py), equation spacing.
- Compliance audit 3 finding fixed: punctuation after inline equation moved inside the OMML object (absorb_math_punct).
- Final: pass6 delivered as chapter/CTK-Android_Chapter.docx (original backed up). Nothing committed.
- 2026-12-12 on author instruction: removed AI Assistance Disclosure from latex/main.tex (+ rebuilt latex/main.pdf) and DOCX; manifest regenerated; pass7 delivered; audits re-run (G1–G4, integrity, visual audit 5).
- 2026-12-12 CAMPAIGN 2 (surgical corrections; details in campaign2/CAMPAIGN2_REPORT.md): baseline 65b747a4… backed up (backups/CTK-Android_Chapter.pre_campaign2.docx); build_docx.py + math_omml.py patched (rebuild from the old scripts reproduced baseline bit-for-bit first): Eq.(1) cardinality bars → native m:d delimiters (LibreOffice ¿ defect); "Section 6" → "Experimental Results" (authorized, only section ref); captions/notes: APA double spacing, 12 pt notes, notes keep-together, last table row keeps with note (caption layout stays single-line "Figure 1. Title" — IGI image guide overrides APA two-line); References heading pageBreakBefore; floats retuned (Table 6 +1 paragraph; baseline float_defer saved in campaign2/baseline/). No prose, reference or figure change.

## Campaign 2 addendum (2026-12-12) — table polish, delivered sha 311305932cf6…
- Table cells padded (45/100 twips), Table 6–8 spanner rules restored as trimmed paragraph borders (cmidrule(l/r) emulation), tabularx X columns equal-width as in LaTeX source (no more orphan-word wraps in Tables 1, 2, 4).
- Verified: 60 pp Word/60 pp LO, G1/G2/G3G4/integrity/refs_compare unchanged vs c2e; only pages 12, 14, 23 differ; media identical; no content change.
