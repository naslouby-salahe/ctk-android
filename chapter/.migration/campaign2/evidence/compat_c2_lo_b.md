# LibreOffice 24.2 compatibility audit, pages 32-61 (part B)

Subject: c2g.docx, sha256 71a4d9e8eb4a... (matches the DOCX named in the task; verified at campaign2/staging/c2g.docx and rendered/_word/in.docx).
Note: /chapter/CTK-Android_Chapter.docx currently has sha f0f3e254dd84 (= c2e), not the audited file. Nothing in this audit refers to it.
Method: each page PNG (l-32..l-61) read individually. Rendering is LibreOffice 24.2, 110 dpi, 61 pages (Word reportedly 60).

## Per-page notes
- 32: Body text only. Heading "Attribution, Replacement, and Calibration" (left, bold) renders correctly. Minus signs, brackets and pp values are intact.
- 33: Text only. About 20% blank at the bottom because the next block (Figure 5 caption, keep-with-next, plus image) moves whole to p34. Renderer pagination, not a defect.
- 34: Figure 5 caption (bold "Figure 5." plus italic title) sits above the image with Note. below it. The image fits the text width and nothing is clipped. Axis labels, markers, legend and the shaded band are all present. OK.
- 35: Text only, about 15% blank at the bottom. Table 6 (keep together) moves to p36. Renderer pagination.
- 36: Table 6 is complete. It has top, header-rule and bottom borders, spanner headings "Recall (%)" and "Test FPR (%)" with partial underlines, and numeric columns right-aligned. No cell wraps and no clipping. Its right edge is about 3 px past the text edge, which is negligible. The Note. paragraph below is intact. Cosmetic quirk: the line "...average precision" breaks early before "by .0201,", leaving a short line. The source XML is a plain run with no nbsp or manual break, so this is a LibreOffice line-breaking quirk. Renderer difference.
- 37: Figure 6 (three-panel plot) is intact within margins with a legible axis label, and its caption and Note. are present. The heading "Client and Family Heterogeneity" is fine.
- 38: Text only.
- 39: Figure 7 (two panels, by family and by target client) is intact. The caption sits above the figure and Note. below. The "Exact Peer Exposure Dose" heading is fine. ρ renders correctly in italic.
- 40: Figure 8 (two panels, legend row, dotted benchmark line, x markers) is intact. The caption and Note. are present.
- 41: Text only. Names such as "McNdroid" render correctly.
- 42: Table 7 is complete, with a spanner header over each pair of columns. The "95% interval" rows are indented, minus signs are intact, and no cell wraps. Caption (Table 7. italic title) and Note. are present.
- 43: Table 8 is complete, with a mid-table second header band (Representation and split / Nonhidden recall / Mean FPR / Peer-present mean FPR). There is a rule between the two bands, the thick bottom border is present, and no wrapping or clipping. Caption and Note. are present. The right edge matches the text edge.
- 44: Figure 9 (timeline boxes Fit / Calibrate / Test, arrows, and the forest plot with legend) is intact and not clipped. Italic p in "p = .01367" renders correctly. Caption and Note. are present.
- 45: Text only. The heading "Robustness Across Study Conditions" is fine.
- 46: Text only. The level-1 heading "Discussion and Practical Implications" is centered and bold.
- 47: Text only.
- 48: Text only.
- 49: Text only.
- 50: Text only. The centered level-1 heading "Threats to Validity" and the left-aligned level-2 heading "Construct and Internal Validity" render correctly.
- 51: Text only. Accented names in citations (Sebastián, Caballero) render correctly.
- 52: Text only. The centered heading "Future Research Directions" is fine.
- 53: Text only. The heading "Conclusion" is centered and bold.
- 54: The Conclusion ends at about 60% of the page, and the rest of the page is blank because References starts on a new page.
- 55: "References" starts on a new page (the heading has explicit pageBreakBefore, so this is safe in Word too). Hanging indents of 0.5 in are correct for every entry. Italics are correct (journal names and volumes). DOIs and URLs wrap inside the margin. No overflow.
- 56: Hanging indents are intact. The very long ICLR URL (Haque) breaks at a character boundary and stays inside the margin. The Hemerik entry is fine.
- 57: Hanging indents are intact. Long mlsys and openreview URLs wrap inside the margin. Diacritics (González, Sánchez) render correctly.
- 58: Hanging indents are intact. "Agüera y Arcas" renders correctly.
- 59: Hanging indents are intact. The reference list ends at about 80% of the page. "Key Terms and Definitions" does NOT have an explicit page break (Heading1, pageBreakBefore=0). It starts on p60 only because the heading plus first definition did not fit in the remaining space here. If Word leaves more room on its equivalent page, the glossary may begin mid-page directly after the references. This is a design-intent question, not a compatibility break. Add pageBreakBefore if the glossary is meant to start a new page in all renderers.
- 60: The glossary heading is centered and bold. Bold run-in terms with sentence definitions render correctly. Nothing is clipped.
- 61: The glossary continues (3 entries) and then the page is blank. This is the final page, and no stray blank page occurs before it.

## Cross-cutting checks
- Corrupted or missing symbols: none. U+2212 minus, en dash, ρ, curly quotes, "±", "·" in figure labels and accented Latin letters all render correctly.
- Tables (6, 7, 8): no wrapped cells, no clipped columns, borders and spanners correct, captions and Notes retained.
- Figures (5-9): all inside the margins, nothing overflows, captions keep with the figure, and Notes follow.
- Blank pages: none. Only partial whitespace from keep-together tables and figures (p33, p35, p54, p59).
- References: start on a new page; the hanging indent is intact on all five pages; long URLs wrap safely.
- Page numbers are present and right-aligned on all pages.
- Pagination: LO has 61 pages vs Word's 60. The difference is expected. The main sources are the keep-together table and figure blocks (p33 and p35 whitespace) and the Key Terms placement.

## DEFECTS
Real defects: none.

Renderer differences (not defects):
1. p36: an early line break before "by .0201," in the AUROC / average precision sentence. LO line-breaking quirk, since the XML is plain text.
2. p33, p35: bottom whitespace from keep-with-next and keep-lines on table and figure blocks. Word pagination will differ, with 60 pages vs 61 in LO.
3. p59-60: Key Terms and Definitions lands on a new page only by natural flow. No explicit page break.

Advisory (optional, author choice): if the glossary must start on its own page in Word as well, set pageBreakBefore on the Key Terms heading.
