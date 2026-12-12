# Visual regression audit, pass 2, part B (pages 21-40)

DOCX sha256 2eceeee155fb01dd39e21b8627fcd484eaeaedffa8e465a335a062a12235e1fe (matches render/c2d/docx.sha256).
Renderer: LibreOffice 24.2, 110 dpi, US Letter. Each page PNG inspected individually.

## Per-page table

| Page | Summary | Defects |
|---|---|---|
| 21 | Body text (dose range, aligned-set sizes); H3 "Chronological Evaluation" | none |
| 22 | Body; centered H2 "Learning and Evaluation Protocol"; H3 "Learners and Training Schedule" | none |
| 23 | Body, Table 4 (caption above, 3 col, within margins), body; whitespace below | D3 (bottom gap ~1.5 in, Figure 3 caption keep-with-next pushed to p24; acceptable) |
| 24 | Figure 3 (caption above, flowchart legible), Note directly under figure, body | none |
| 25 | H3 "Thresholds and Evaluation Populations", body, inline math (1 − α, α) fine | none |
| 26 | Body; H3 "Paired Inference and Evidence Status" | none |
| 27 | Body; four bold run-in indented definition paragraphs | none |
| 28 | H3 "Reproducibility" with monospace commit hashes; centered H2 "Experimental Results" | D4 (monospace hashes render visibly larger than TNR 12; cosmetic) |
| 29 | H3 "Primary Decomposition and Natural Scarcity"; Table 5 (3 data cols, 95% interval rows indented, right-aligned, within margins); Note under table | D1 (Note touches table bottom rule) |
| 30 | Body carry-over; Figure 4 (two panels, legible), Note under figure; body | none |
| 31 | Body; H3 "Attribution, Replacement, and Calibration" | none |
| 32 | Body only; bottom gap ~1 in | none |
| 33 | Body carry-over; Figure 5 (forest plot with legend), Note under figure; body | D2 (extra whitespace band between caption and figure) |
| 34 | Body; H3 "Learning Strategies and Competing Detection Objectives"; bottom gap ~1 in (Table 6 moved) | D3 (acceptable, caption kept with table) |
| 35 | Body; Table 6 (spanner headers Recall (%) gridSpan 4 / Test FPR (%) gridSpan 2, 7 cols, within margin); Note; body | D1 (Note touches table bottom rule) |
| 36 | Body; Figure 6 (three panels, legible), Note under figure; H3 "Client and Family Heterogeneity" | D5 (Worst-client panel tick "24" reaches ~x=835 px vs right margin ~825 px; image edge likely inside margin, tick label visually flush/slightly beyond text block) |
| 37 | Body only (family-level results; "adwo, gappusin, hiddad" real words) | none |
| 38 | Body carry-over; Figure 7 (two panels, legible), Note under figure; H3 "Exact Peer Exposure Dose" | D2 (extra whitespace band between caption and figure) |
| 39 | Figure 8 at top (caption, two-panel plot, legend), Note under figure; body | none |
| 40 | Body; H3 "Sensitivity to Feature Representation"; bottom gap ~1 in (Table 7 follows on next page) | D3 (acceptable) |

Page numbers 21-40 are sequential and right-aligned in the header on every page. No blank pages, no corrupted symbols (minus signs, rho, mu, alpha, plus-minus, en dashes render correctly), no clipped content, no orphaned headings, no table splits, no figure distortion, no caption/object separation, no detached notes in this range.

## DEFECTS

Ship-blocking: none.

Minor:
- D1 (pp. 29, 35): the table Note sits flush against the table's bottom rule, with no space before. Figure notes (pp. 24, 30, 33, 36, 38, 39) have a visible gap above. The note is attached (correct), but the spacing is inconsistent between tables and figures. Check whether Word renders the same spacing; Word may differ from LibreOffice here.

Cosmetic:
- D2 (pp. 33, 38): Figures 5 and 7 show about 60 px (0.55 in) of whitespace between caption and plot, versus about 35 px for Figures 3, 4, 6 and 8. This is likely padding inside the image PNGs. The caption is still adjacent to its figure.
- D3 (pp. 23, 32, 34, 40): bottom gaps of about 1 to 1.5 in, from keep-with-next/widow control before a caption, table or figure. Expected behavior, not a defect.
- D4 (p. 28): the monospace commit hashes (36807f0, 9bf24e3) look larger than the surrounding TNR text.
- D5 (p. 36): the rightmost tick label ("24") on Figure 6 is flush with or marginally beyond the right text margin. Not clipped. Verify in the source figure that the image width fits inside the text block.

Renderer-difference: none observed in this range. Math is limited to inline italic Greek and sub/superscripts (p-sub-Holm on p. 29 renders correctly); no display equations on these pages.
