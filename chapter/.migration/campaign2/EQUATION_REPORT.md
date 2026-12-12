# Equation audit (campaign 2)
Baseline DOCX sha256 65b747a4… (pre-campaign) vs final candidate c2e.

## Equation (1) — defect, root cause, repair
- Source (latex/sections/ctk-framework.tex:43-50) and main.pdf: r^g_{a,s,c}(α) = Σ_{x∈T^g_{s,c}} 𝟏{z_{a,s,c}(x) > τ_{a,s,c}(α)} / |T^g_{s,c}| .   (numbered (1))
- Reproduced in LibreOffice 24.2 (page 14 of 59-page baseline): denominator rendered `¿ T ∨ ¿ . ¿` with red inverted question marks.
- Root cause (OOXML): the denominator held the cardinality bars as two bare operator runs `<m:r><m:t>|</m:t></m:r>` (pandoc output) instead of a delimiter object. Word accepts this, but LibreOffice's OMML→StarMath import maps a lone `|` to the infix OR operator `∨`, so each bar lacked an operand (red ¿ markers) and the trailing '.' was absorbed into the denominator.
- Repair: `math_omml.fix_bar_delimiters()` wraps each pair of bar runs and the content between them in a native `<m:d>` with `<m:begChr m:val="|"/><m:endChr m:val="|"/>`. Same content, same indices, still an editable Word equation (no image, no plain text). Only this equation contained `|` operator runs (38 cached OMML objects scanned).
- Verification: structural diff — Eq.(1) text content identical except the delimiter wrapper (tracked in diff_c2e.md); Word render (16.0.20625) p.14 and LibreOffice 24.2 render p.14 inspected at 110 dpi: clean fraction, Σ over x∈T^g_{s,c} with indicator in numerator, |T^g_{s,c}| in denominator with clean bars, trailing period, (1) right-aligned. Word OMath object count unchanged (13).
- Numerator and denominator mathematically identical to source (T^g_{s,c} with sub 's,c' and sup 'g'; indicator 1{z_{a,s,c}(x) > τ_{a,s,c}(α)}).

## Other mathematics
- 13 OMML objects: 4 display equations (1)-(4) + 9 inline (C, H_{s,c} [script H via \mathcal], c∈C, T^g_{s,c} ×2, τ_{a,s,c}(α) , R^g_{a,s}(α), r^g_{a,s,c}(α), and the punctuation-absorbing variants), plus simple inline expressions typed as italic Word text (z_{a,s,c}(x), L_s, A_{m,s}, P_{m,s}, F_s …) as IGI's math guide permits.
- Missing inline symbols in text extraction: extraction limitation, not a rendering defect. `m:t` runs inside `m:oMath` are skipped by ordinary DOCX→text tools (python-docx paragraph.text, pandoc plain); the structured dump (campaign2/scripts/dump_paras.py) shows all of them as {M:…}; all pages 13-15 inspected visually in Word and LibreOffice with all symbols present.
- Equations (2),(3),(4): inspected, no defect, not modified (baseline OMML byte-identical in the final document).
- Renderer differences (not defects): LibreOffice draws \mathcal H as italic H and widens superscript word-like labels (CTK, pool, total); Word renders the script H and tight superscripts.
- Not done: MathType objects (cannot be produced here; IGI Math Guide 2025 accepts Word Equation Tools, but the author checklist says MathType — confirm with the editor).
