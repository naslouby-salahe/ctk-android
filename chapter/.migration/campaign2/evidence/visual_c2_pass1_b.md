# Visual audit, pass 1b: pages 21-40 (Word render c2a, 110 dpi)

DOCX sha256 5b85acf2e311ce448d69ae01faae62a21d8c9dbab9a18a9a9b1732be7d7756f8
Method: each PNG w-21..w-40 opened individually. Page number (top right) equals PDF page on all 20 pages.
No corrupted/missing symbols observed (minus signs, mu, rho, alpha, subscript p_Holm, brackets, en dashes all render). No blank pages, no clipped tables, no text outside margins.

| Page | Content | Defects |
|---|---|---|
| 21 | Dose range end of Data/Design; common-app alignment paragraph; "Chronological Evaluation" heading + text | None |
| 22 | Chronological text cont.; permissions/static representation paragraph; centered heading "Learning and Evaluation Protocol"; "Learners and Training Schedule" heading + paragraph | None |
| 23 | Paragraph cont.; Table 4 (Primary Learners and Training Schedules) with caption above, intact on one page; FedAvg/FedProx text | Whitespace of about 3 lines at page bottom (Figure 3 does not fit); acceptable, cosmetic. Table 4 has no note (none expected) |
| 24 | Figure 3 (federated optimization diagram) with caption above and Note directly under; text on personalization/GBT | None. Figure labels legible, no distortion |
| 25 | "Thresholds and Evaluation Populations" heading + text | None |
| 26 | Metrics text; "Paired Inference and Evidence Status" heading + text | None |
| 27 | Paired inference cont.; four indented bold-run-in evidence-class paragraphs | None |
| 28 | "Reproducibility" heading + 2 paragraphs (monospace commit hashes); centered heading "Experimental Results" + intro | None |
| 29 | "Primary Decomposition and Natural Scarcity" heading; Table 5 with caption above, Note below; text | Table 5 Note sits flush against the table's bottom rule (no gap), cosmetic |
| 30 | Text; Figure 4 (two-panel) caption above, Note below; text | None. Panels legible |
| 31 | Natural-scarcity text; "Attribution, Replacement, and Calibration" heading + text | None |
| 32 | Placebo / matched-replacement / threshold text | None |
| 33 | Text; Figure 5 (forest plot) caption, figure, Note directly below; text | Gap of roughly 0.5 inch between caption and figure top (extra internal figure whitespace), cosmetic |
| 34 | Text; "Learning Strategies and Competing Detection Objectives" heading; Table 6 caption + table; start of Note | Table 6 Note splits across pp 34/35 (3 lines on 34, 2 lines on 35); Note flush against table bottom rule; "Nonhidden" column header crowds "Worst" header and sits outside the "Recall (%)" span, minor/cosmetic |
| 35 | Note continuation (2 lines); results text | Note continuation on next page (see p34) |
| 36 | Text; Figure 6 (three panels) caption, figure, Note; "Client and Family Heterogeneity" heading + text | None. Panel titles wrap to two lines but are readable |
| 37 | Family-level results text | None |
| 38 | Text; Figure 7 (two panels) caption, figure, Note; "Exact Peer Exposure Dose" heading + text | Extra whitespace (about 0.5 inch) between caption and figure top, cosmetic |
| 39 | Figure 8 (two panels) at top with caption and Note; dose text | Figure 8 x-axis tick labels "0 10 25" are tightly spaced, almost touching, cosmetic. Large caption-to-figure gap, cosmetic |
| 40 | Dose text end; "Sensitivity to Feature Representation" heading + text | About 1.5 lines of whitespace at page bottom (next page presumably starts with Table 7 / keep-with-next); cosmetic. Verify Table 7 caption/table stay together on p41 |

## DEFECTS

Ship-blocking: none.

Minor:
- p34-35: Table 6 Note splits across pages (3 lines on p34, 2 lines on p35). Note is attached to its table but broken across the page break.
- p34: Table 6 header "Nonhidden" column nearly touches "Worst" header and is outside the "Recall (%)" group span; check intent.

Cosmetic:
- p29, p34: Table Notes sit flush against the table's bottom rule with no spacing (Tables 5 and 6).
- p33, p38, p39: extra whitespace between figure caption and the figure image (Figures 5, 7, 8), about 0.5 inch; inconsistent with Figures 3, 4, 6 which are tighter.
- p39: Figure 8 x-axis ticks "0 10 25" crowded at the left of each panel.
- p23: about 3 lines of unused space at page bottom because Figure 3 moved to p24 (unavoidable).
- p40: about 1.5 lines of spare space at bottom (probable keep-with-next of following table).
