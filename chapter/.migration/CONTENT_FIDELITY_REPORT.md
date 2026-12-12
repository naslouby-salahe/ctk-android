# CONTENT FIDELITY REPORT
Candidate: `staging/FINAL_CANDIDATE.docx` sha256 `6fcaeaf3f78f7b0a4b074f957369f56480cd318f743eae21b1a1e5c167d712a8`
Authority: `chapter/latex/main.pdf` (isolated rebuild of the LaTeX sources produces identical text; 33 pp). LaTeX tree verified unchanged by `scripts/manifest.py verify` (510 files, MANIFEST OK).

## Result
Unauthorized text changes: **0**. Unexplained discrepancies: **0**. Numbers, math, citations, references and reference metadata: preserved.

## G1 – structural/semantic comparison (independent pandoc AST of the LaTeX vs. DOCX) — `evidence/g1_pass5.json`
- 198 pandoc blocks vs 212 DOCX blocks; 169 equal in order, floats compared as multisets (23/23 identical: 9 figure captions, 8 table captions, notes).
- 2 mismatch groups, both explained: (1) the paragraph that spans display equation (1) is split into the paragraph before and "where …" after (display equation is its own paragraph in Word); (2) the added "References" Heading 1 (BibLaTeX prints the heading itself; Word needs a typed one).
- 50/50 citation nodes. Tables: pandoc cannot parse the 3 booktabs/cmidrule tables, which are covered by G2/G4 instead.
## G2 – rendered text, Word PDF vs `main.pdf` — `evidence/g2_pass5.json`
- Same extraction method on both: 16,276 vs 16,303 words, +27 tokens in DOCX. Token multiset: 88 only-in-main.pdf, 115 only-in-DOCX. Every one is a tokenization artefact, none is a lexical difference:
  - inline math glyph merging in the LaTeX PDF (`Hs,cdenote` vs `Hs,c` `denote`, `p=` vs `p` `=`, `ΔCTK`, `m,s=`…);
  - caption labels `Table N` → `Table N.` (IGI caption format; adds the period only);
  - URL/DOI line-wraps (`https://d`+`oi.org…`) and one hyphenation (`learn`/`learning`).
- Raw-LaTeX leakage found at pass1 (`\texttt{36807f0}`, `\texttt{9bf24e3}`) was a conversion defect; fixed in the parser (`\href{…}{\texttt{…}}` now parsed recursively). Verified absent in every later pass.
## G3 – numeric tokens — `evidence/g3g4_pass5.json`
649 numeric tokens in the LaTeX text vs 643 in the DOCX; 0 only-in-DOCX; the 6 only-in-LaTeX are layout specifications in the LaTeX source (`.18`, `0.25`, `0.24`, `3`, `2`, `2`: column widths/sizes), not manuscript values. 0 scientific-number discrepancies.
## G4 – inventory
Sections 10 numbered + 3 starred (+ References) = 14 Heading 1; 29 Heading 2; 8 tables (native Word); 9 figures (9 images); 4 numbered equation paragraphs; 31 references; 13 list items; 11 key terms; 0 footnotes. All equal to LaTeX counts. 0 raw-LaTeX/placeholder paragraphs.
## Citations and references
- 50/50 in-text citations located in order; rendered by the manuscript's own biblatex-apa engine from `references.bib` (no generative step).
- 31/31 reference entries: authors in order, year, title, venue, volume/number, pages/eid, DOI/URL present, no "et al.": 0 failed checks.
- Cross-check against `references_pdf/reference-inventory.csv` (`evidence/refs_vs_inventory.json`): 31/31 bib keys present in inventory; year, DOI and title agree for all; the 4 flagged name differences (Augello2025/2026, Feng2025, Khreasat2026) are surname-parsing artefacts of my string comparison ("De Paola", "Lo Re", "Huertas Celdrán", "Villarrubia González" are compound surnames in both sources). 10 inventory rows (candidate keys) are not cited in the chapter. **No metadata changed; no pre-existing bibliographic inaccuracy found by these checks.**
## Presentation differences (not content)
- Display equations (2)–(4), an `align` block in LaTeX, are three separately numbered Word equations: alignment at "=" not preserved.
- Simple inline statistics (`p = .00195`, `ρ = .294`) are typed as italic Times text rather than equation objects (IGI math guide permits simple typed expressions); complex expressions are native OMML.
- Double spacing, 12 pt Times New Roman, and float placement make the DOCX 59 pages vs 33 in LaTeX.
- Figures are placed as 600-dpi renders of the original vector PDFs; separate TIFFs are in `chapter/figures_submission/`.
