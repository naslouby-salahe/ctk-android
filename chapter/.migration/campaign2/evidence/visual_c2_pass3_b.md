# Visual audit, c2 pass 3, auditor B (pages 21-40)

- DOCX sha256: f0f3e254dd8441f95ce8feb28cfc1c43a44d6e05d40022149af469a86a37cfb1 (matches campaign2/staging/c2e.docx; chapter/CTK-Android_Chapter.docx is a different file and was not audited)
- Renderer: Microsoft Word 16, 110 dpi US Letter PNGs, campaign2/render/c2e/w-NN.png
- Total pages: 60. Pages inspected: 21-40 (each opened individually; Table 6 header also viewed at 2x crop)

## Per-page table

| Page | Content | Defects |
|---|---|---|
| 21 | Dose/alignment paragraphs; "Chronological Evaluation" heading + text | none |
| 22 | End of chronological/permissions text; centered "Learning and Evaluation Protocol"; "Learners and Training Schedule" | none |
| 23 | Table 4 (caption above, 10pt body, single table, no split); FedAvg paragraph | Blank band at page bottom (~2.3 in) because Figure 3 moves to next page (cosmetic) |
| 24 | Figure 3 (caption above, diagram legible, undistorted), Note directly below; personalization paragraph | none |
| 25 | "Thresholds and Evaluation Populations" heading, two paragraphs; symbols alpha, minus render correctly | none |
| 26 | Metric definitions; "Paired Inference and Evidence Status" | none |
| 27 | Inference text; four bold run-in indented items | none |
| 28 | "Reproducibility" (monospace hashes), "Experimental Results" centered heading | Blank band at bottom (~1.3 in) before next heading (cosmetic) |
| 29 | "Primary Decomposition and Natural Scarcity"; Table 5 (caption, no split) + Note directly below | none |
| 30 | Paragraph; Figure 4 (two panels, legible), Note; text | none |
| 31 | Text; heading "Attribution, Replacement, and Calibration" | none |
| 32 | Text only | Small blank band at bottom (~1 in), cosmetic |
| 33 | Text; Figure 5 (caption, forest plot, legend legible), Note | Extra whitespace (~0.5 in) between caption and plot area (inside image padding); inconsistent with other figures (cosmetic) |
| 34 | Text; "Learning Strategies and Competing Detection Objectives" | Blank band at bottom (~1.2 in; widow control pushed lines to p35) (cosmetic) |
| 35 | Table 6 (caption, spanner header, body, no split) + Note; text | Spanner rules under "Recall (%)" and "Test FPR (%)" run as one continuous line with no gap (cosmetic, APA prefers separate rules) |
| 36 | Figure 6 (three panels, legible) + Note; "Client and Family Heterogeneity" | none |
| 37 | Text only; Greek rho renders correctly | none |
| 38 | Figure 7 (two panels, legible) + Note; "Exact Peer Exposure Dose" | Whitespace (~0.5 in) between caption and plot inside image (cosmetic); family labels lowercase in figure vs capitalised in prose (cosmetic) |
| 39 | Figure 8 (two panels, legend, legible; x ticks "10 25" tight but readable) + Note; text | none |
| 40 | Text; "Sensitivity to Feature Representation" | Blank band at bottom (~1.3 in) before Table 7 (page 41, outside range) (cosmetic) |

## DEFECTS

- Ship-blocking: none.
- Minor: none.
- Cosmetic:
  1. p23 and p28, p34, p40: unused bottom whitespace from keep-with-next/widow control and object pushed to the next page (p23 largest, ~2.3 in).
  2. Figures 5 and 7 (p33, p38) have ~0.5 in blank padding between caption and plot; Figure 3 and 4 have less. Inconsistent gap.
  3. Table 6 (p35): spanner rules are joined, not separate.
  4. Fig. 8 (p39) x-axis tick labels 10 and 25 nearly touch.
  5. Family names lowercase in figures, capitalised in text (p37 vs p38/39).

No corrupted symbols, orphaned headings, blank pages, table splits, clipped figures, margin violations or page-number errors seen. Page numbers top right match 21-40.
