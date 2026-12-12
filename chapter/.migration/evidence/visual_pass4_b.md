# Visual audit pass 4 (part B): pages 31-59

Date: 2026-12-12. Source: /home/naslouby/Projects/ctk-android/chapter/.migration/rendered/pass6/pg-31.png ... pg-59.png
Pages inspected: 29 (pg-31 through pg-59, each opened individually; pg-34 additionally cropped/zoomed for Table 6 header).

## Per-page table (31-59)

| Page | Status | Finding | Severity |
|---|---|---|---|
| 31 | OK | Body text; level-2 heading "Attribution, Replacement, and Calibration" not stranded; math/minus signs render correctly. Bottom gap ~10%. | - |
| 32 | OK (known) | Text ends ~80% down; ~20% white gap before Figure 5 (kept-together float) - known gap type. | low (known) |
| 33 | OK | Figure 5 with caption above, note below, all on one page; forest plot legible, within margins, shaded band visible. | - |
| 34 | OK | Table 6: caption above, note below, same page; numeric cells do not wrap; top/header/bottom rules present. "Recall (%)" spanner known. | - (known spanner) |
| 35 | OK (known) | Text ends ~72% down; ~25% gap before Figure 6 (kept-together float). | low (known) |
| 36 | OK | Figure 6 three-panel figure, caption above, note below, legible; "Client and Family Heterogeneity" heading followed by text. | - |
| 37 | OK (known) | Text ends ~78%; ~20% gap before Figure 7. Greek rho (italic) and minus signs render. | low (known) |
| 38 | OK (known) | Figure 7 + note intact; text ends ~72%; ~25% gap before Figure 8. | low (known) |
| 39 | OK | Figure 8 two-panel; x tick labels "0 10 25" tightly spaced but legible; caption/note correct. | - |
| 40 | OK | Body text; heading "Sensitivity to Feature Representation" fine; ~10% bottom gap (natural before Table 7 paragraph flow). | - |
| 41 | OK | Table 7: caption above, note below, spanners "Federation-wide (pp)" / "Own-domain (pp)" clean; indented "95% interval" rows; no wrapping. Heading "Chronological Evaluation" followed by 2 lines of text (not stranded). | - |
| 42 | OK | Table 8 two-block layout with repeated header row; rules present; no wrapping; caption/note attached. | - |
| 43 | OK | Figure 9 (timeline boxes + forest plot), caption above, note below, within margins. | - |
| 44 | OK | Body text; heading "Robustness Across Study Conditions" followed by text. | - |
| 45 | OK | Level-1 centered bold heading "Discussion and Practical Implications" and level-2 left bold heading consistent with earlier styles. | - |
| 46 | OK | Continuous body text; ~8% bottom gap; no defects. | - |
| 47 | OK | Heading "Choosing Operating Outcomes for Clients" (level 2) followed by full paragraph; no defects. | - |
| 48 | OK | Level-2 "Using the Framework Under Drift"; level-1 centered "Threats to Validity" with two body lines below it (not stranded). | - |
| 49 | OK | Level-2 "Construct and Internal Validity"; APA in-text citations (Sebastián & Caballero, 2020; Arp et al., 2022) render with accents correctly. | - |
| 50 | OK | Level-2 headings "Statistical and Temporal Validity" / "External and Operational Validity"; latter has 2 body lines before page break (acceptable). Italic t renders. | - |
| 51 | OK | Level-1 centered "Future Research Directions"; ~12% bottom gap. | - |
| 52 | OK | Level-1 centered "Conclusion"; body continuous. | - |
| 53 | OK (known) | "AI Assistance Disclosure" then "References" heading starting mid-page (known). Hanging indent correct (first line flush, continuation indented 0.5 in), DOIs/URLs inside margins. | low (known) |
| 54 | OK (known) | Reference entries with hanging indent; ~15% bottom gap before the long Feng et al. entry/next page (known gap type). | low (known) |
| 55 | OK (known) | Long ICLR/LAMDA URL wraps in two lines but stays within right margin (not into margin); ~20% bottom gap before the next 3-line entry (known). | low (known) |
| 56 | OK | Long mlsys URL wraps within margins; McMahan et al. entry splits across 56-57 (3 lines + 3 lines), hanging indent preserved on continuation. | - |
| 57 | OK | Continuation of McMahan entry then Ongun...Sabbah; italics for journal/volume correct; DOI lines inside margin. | - |
| 58 | OK | Last references (Sebastián, Shao, Zhang) then centered bold "Key Terms and Definitions" starting mid-page, followed by 5 entries (bold term + definition). Key Terms not alphabetical (known). | low (known) |
| 59 | OK | Remaining Key Terms; document ends ~45% down the page; page number 59 present; no stray content after. | - |

Page-number continuity: 31-59 all present, consecutive, top right, no blank pages, no missing pages.

## Distinct issues, ranked

1. (low, known) Bottom white gaps of roughly 20-28% before kept-together floats: pp. 32 (~20%, before Fig 5), 35 (~25%, before Fig 6), 37 (~22%, before Fig 7), 38 (~25%, before Fig 8); and ~15-20% before long reference entries on pp. 54-55. Accepted.
2. (low, known/new nuance) Table 6 (p. 34): the spanner rules are segmented 3 + 3 columns (rule under "Recall (%)" covers Fed./Own/Worst; the next rule starts under Nonhidden and runs to Worst), while the labels are centered as if Recall spans four columns and "Test FPR (%)" spans two. So "Nonhidden" sits under the Test FPR rule though it is a recall column. Already accepted per the four-column spanner note; values, rules and note are otherwise intact; no wrapping.
3. (low, known) Key Terms (pp. 58-59) not alphabetical.
4. (low, known) References heading starts mid-page (p. 53); Key Terms and Definitions heading also starts mid-page (p. 58) rather than on a new page; style choice, not a defect.
5. (low, new, cosmetic) Key Term "Federation-Wide Unseen Recall" (p. 59) definition opens by repeating the term ("Federation-wide unseen recall is the recall obtained ..."), unlike other entries; wording nit only.
6. (low, new, cosmetic) Figure 8 (p. 39) x-axis tick labels "0 10 25" are tightly spaced; legible at 100 dpi, no overlap.
7. (low, informational) Reference capitalization of proceedings titles differs between entries (title case for Allix, Arp; sentence case for Li 2020, McMahan 2017 edited volumes) - consistent with APA 7 treatment of conference papers vs. book-style proceedings; no action required.

Checked and clean: no raw LaTeX/placeholders, no broken glyphs (minus signs, Greek rho, accented names, brackets render), no clipped/over-margin figures or tables (Figs 5-9, Tables 6-8), captions directly above and notes directly below on the same page for all 5 figures and 3 tables, no stranded headings, heading hierarchy consistent (centered bold level 1; left bold level 2), no mixed body fonts, no duplicated or missing content visible, no long URL running into the margin.

## Verdict

SHIP-BLOCKING defects: none
