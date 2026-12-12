# Visual Audit Pass 1 (part b): pages 31-59

Date: 2026-12-12
Pages inspected: 29 (31-59, each opened individually)

| page | status | finding | severity |
|---|---|---|---|
| 31 | OK | Text only; minus signs, brackets render; Level-2 heading left bold. | - |
| 32 | ISSUE | About 45% of page blank below last paragraph: Figure 5 plus note is pushed whole to p33. | medium |
| 33 | OK | Figure 5: caption above, figure inside margins and legible, Note below. | - |
| 34 | OK | Text only; Level-2 heading near bottom has 4 lines after it (not stranded). | - |
| 35 | OK | Table 6: caption above, rules present, note below, no overflow. Minor: "Nonhidden" column sits outside the "Recall (%)" spanner although it is a recall value (check against LaTeX). | low |
| 36 | OK | Figure 6 three panels readable; caption above, note below. | - |
| 37 | ISSUE | About 20% blank at page bottom (Figure 7 moved to p38). | low |
| 38 | ISSUE | Figure 7 and note OK. Inline "Spearman rho = .408," renders in math font (Cambria Math style) unlike surrounding Times New Roman; same for rho = .294. | low |
| 39 | OK | Figure 8 caption above, within margins, legible, note below. | - |
| 40 | OK | Text only; headings consistent. | - |
| 41 | ISSUE | Table 7: narrow numeric columns force 95% interval brackets to wrap to two lines ("[5.90, / 11.61]", "[-9.91, / -3.87]", "[-10.06, / -4.09]", "[-14.56, / -2.53]", "[-9.06, / 6.04]"; also "[5.01, / 18.31]"). Rows uneven, hard to read. Caption/note placement and rules fine. | medium |
| 42 | ISSUE | Table 8 contains an internal second header row (Nonhidden recall / Mean FPR / Peer-present mean FPR) with "Representation and split" repeated and only a thin rule: reads as two stacked tables in one frame (check against LaTeX). Fits within margins. | low |
| 43 | ISSUE | Figure 9 (timeline boxes + forest plot) fine. Inline p-values ("p = .01367", "p = .10938") in math font, inconsistent with body font. | low |
| 44 | OK | Text only; Level-2 heading consistent. | - |
| 45 | OK | Level-1 "Discussion and Practical Implications" centered bold; consistent. | - |
| 46 | OK | Text only; Level-2 heading fine. | - |
| 47 | OK | Text only. | - |
| 48 | OK | Text only. | - |
| 49 | OK | Level-1 "Threats to Validity" centered bold followed by Level-2 left bold; fine. Slight white space at bottom (~10%), acceptable. | - |
| 50 | ISSUE | Italic "t" in "paired t tests" is in math font (different glyph from Times New Roman italic). Citations render correctly. | low |
| 51 | OK | Level-1 "Future Research Directions" centered bold; Level-2 left bold. | - |
| 52 | OK | Level-1 "Conclusion" centered bold. | - |
| 53 | OK | "AI Assistance Disclosure" and "References" centered bold; first reference begins at page bottom with 3 lines (hanging indent correct). | - |
| 54 | OK | Hanging indent correct; DOIs on own lines; no overflow. | - |
| 55 | OK | Hanging indent correct; long ICLR URL wraps inside margin. About 15% blank at bottom (keep-together), acceptable. | - |
| 56 | OK | Hanging indent correct; long mlsys URL wraps. | - |
| 57 | OK | Hanging indent correct. | - |
| 58 | OK | References end; "Key Terms and Definitions" centered bold level-1; first two entries fit below heading (not stranded). Bold term + period run-in style; no hanging indent (fine). | - |
| 59 | OK | Key terms continue; no overflow. Page-number continuity 31-59 verified at top right on every page. Key terms are not alphabetical (CTK, Controlled Exposure, Federated Learning, Locally Unseen..., Residual..., Own-Domain..., Federation-Wide...) -- ordering/content matter, not rendering. The list may continue past p59 (outside range). | low |

## Summary of distinct issues (ranked)

1. (medium) p32: large white gap (~45% of page) before Figure 5, which is moved whole to p33.
2. (medium) p41: Table 7 interval columns too narrow; bracketed 95% intervals wrap onto two lines in several cells.
3. (low) p42: Table 8 has a mid-table repeated header block ("Representation and split" twice), looks like two stacked tables.
4. (low) pp38, 43, 50: inline statistical symbols (rho, p, t) rendered in math font rather than Times New Roman.
5. (low) p37: ~20% blank at page bottom before Figure 7.
6. (low) p35: Table 6 "Nonhidden" column outside the "Recall (%)" spanning header (verify against LaTeX).
7. (low) p59: Key Terms entries not alphabetical (verify intended against source).

No missing/duplicated content, no broken minus signs or Greek letters other than font mismatch, no figures or tables clipped or overflowing margins, no stranded headings, no blank pages found in pp 31-59. Captions are directly above all tables/figures (Fig 5-9, Tables 6-8) with notes directly below. Page numbers are top right and continuous. Reference hanging indent correct on pp 53-58. No numbered displayed equations occur in this range.
