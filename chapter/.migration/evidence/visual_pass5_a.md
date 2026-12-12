# Visual audit pass 5 - part A (pages 1-30)
Date: 2026-12-12. Pages inspected: 30 (pg-01.png .. pg-30.png in rendered/pass7, each opened individually). Pagination continuous 1-30, page number top right on every page, no blank pages.

## Per-page table
| Pg | Status | Finding | Severity |
|----|--------|---------|----------|
| 1 | OK | Title block, authors, affiliations, Abstract, Introduction start; page number 1 top right; clean. | - |
| 2 | OK | Body text only; ~8% bottom gap (normal). | - |
| 3 | OK | Body, italic terms, "Research Questions" heading (left bold) + RQ1; ~7% gap. | - |
| 4 | OK | RQ2-RQ4, "Contributions and Chapter Organization" heading, numbered items 1-2; ~15% bottom gap before item 3 (orphan control), acceptable. | low |
| 5 | OK | Items 3-5, paragraph, centered heading "Background and Related Work"; ~8% gap. | - |
| 6 | OK | Text, left bold sub-heading; no math issues. | - |
| 7 | OK | Body text only. | - |
| 8 | OK | Body text; heading "Federated Learning Under Uneven Threat Coverage". | - |
| 9 | OK | Body text only. | - |
| 10 | OK | Text ends ~78% down; ~20% bottom white gap (next page presumably starts with kept-together float/heading) - known-class gap, verify on p.11. | low (known) |
| 11 | OK | Heading "Comparing Exposure Designs" + text; ~17% bottom gap before kept-together Table 1 (known gap class). Table 1 referenced in text. | low (known) |
| 12 | OK | Table 1: caption directly above, 4 columns, top/header/bottom rules present, no overflow, note directly below on same page; text follows. Table cells not numeric. | - |
| 13 | OK | Centered level-1 heading "Complementary Threat Knowledge Framework", paragraph, level-2 heading, inline math (C, H_{s,c}, c in C) renders (Cambria Math, known) with normal line spacing; ~18% bottom white (text ends ~75% down) before kept-together Table 2 (known). | - |
| 14 | OK | Table 2 (caption above, rules ok, no overflow) at top; Figure 1 referenced but figure is elsewhere (see later page); heading "Recall Contrasts"; Eq. (1) with right-margin number (1), fraction/summation render correctly. Inline "instance x" is upright x (matches LaTeX source, which also leaves x unitalicised); inline z_{a,s,c}(x) italic text font vs Cambria elsewhere - mixed inline math fonts (cosmetic). | low |
| 15 | OK | Text continues after Eq (1) ("where R ... is the average of r ...": same in LaTeX source, R is never displayed - source-level). Equations (2)-(4) aligned with right-margin numbers (2)(3)(4), superscripts/subscripts legible. ~14% bottom gap. | low |
| 16 | OK | Figure 1 (caption above, Note below, same page), artwork within margins, all labels/legend legible; level-1 heading "Datasets and Controlled-Exposure Study Design" + level-2 "Corpus and Client Construction" follow; text fills page. | - |
| 17 | OK | Table 3: caption above, 5 columns, numerics right-aligned and not wrapped, rules (top, header, above Total, bottom) present, narrower than text block and centered (acceptable); heading "Identity Groups, Partitions, and Target Eligibility" with text following on same page. | - |
| 18 | OK | Figure 2 (caption above, note below same page, flow diagram legible, arrows intact, within margins); ~13% bottom gap. | low |
| 19 | OK | Body text; heading "Training Samples and Design Extensions" has 2 lines under it (not stranded). Lowercase family names ("frmy") are in source (LaTeX has same) - not a defect. | - |
| 20 | OK | Body text only; ~9% bottom gap. | - |
| 21 | OK | Body text; "Chronological Evaluation" heading with text; ~9% gap. | - |
| 22 | OK | Body text; level-1 centered heading "Learning and Evaluation Protocol" followed by one paragraph then level-2 heading (consistent with source hierarchy); ~11% gap. | - |
| 23 | OK | Table 4: caption above, 3 columns, rules correct, no overflow (rightmost cell "FedAvg schedule, strength 0.1" reaches but does not cross margin), no note in source; inline mu rendered in italic. ~27% bottom gap before kept-together Figure 3 (known). | low (known) |
| 24 | OK | Figure 3: caption above, Note below, same page; artwork within margins, legible; arrowhead overlap at "Aggregate" input is the known artwork issue. ~12% gap. | known |
| 25 | OK | Level-2 heading "Thresholds and Evaluation Populations" at top; inline alpha / "1 - alpha" render fine; text only. | - |
| 26 | OK | Body text; level-2 heading "Paired Inference and Evidence Status" with text; ~9% gap. | - |
| 27 | OK | Body text; run-in bold list (4 items, indented) renders properly; ~10% gap. | - |
| 28 | OK | Level-2 heading "Reproducibility"; GitHub URL plain text; commit hashes in monospace (intentional); level-1 centered heading "Experimental Results" with text; ~12% gap. | - |
| 29 | OK | Level-2 heading, text with inline p-values and subscript pHolm; Table 5: caption above, note below same page, numerics right-aligned, interval rows indented, no wrap/overflow, rules present. | - |
| 30 | OK | Figure 4 (caption above, note below, two panels legible, axes/labels within margins); text before and after; Section 4 results text flows. | - |

## Distinct issues (ranked)
1. (low, cosmetic, source-level) Inline math in Section 3 mixes fonts: some symbols are Cambria Math objects, others (z_{a,s,c}(x), L_s, A_{m,s}, P_{m,s}, F_s) are italic Times text; Cambria Math itself is known/accepted.
2. (low, source-level) p.14 "for instance x" has upright x (same in LaTeX source), unlike italic z(x); p.15 "where R_{a,s}^g(alpha) is the average of ..." follows Eq. (1) with no displayed definition of R (identical in LaTeX source, so not a conversion defect).
3. (low) p.10 about 12% white at bottom and p.4 ~15% (item-list/heading keep rules); p.11, 13, 15, 18, 23 bottom gaps up to ~18-27% before kept-together Table/Figure floats - known class, not counted.
4. (known) Figure 3 arrowhead overlap at "Aggregate" (p.24); Cambria Math in equations (pp.13-15).

Checked and clean: Tables 1-4 and Table 5 (pp.12, 14, 17, 23, 29): caption directly above, note directly below on same page where a note exists, top/header/bottom rules present, numerics right-aligned and unwrapped, no margin overflow. Figures 1-4 (pp.16, 18, 24, 30): caption above, note below, same page, within margins, legible. Equations (1)-(4) (pp.14-15): right-margin numbers present, rendering correct. No raw LaTeX, placeholders, broken characters, stranded headings, duplicated or missing content observed. Heading hierarchy consistent (level-1 centered bold, level-2 left bold). Hash strings on p.28 are intentional monospace.

Verdict: SHIP-BLOCKING defects: none (pages 1-30)
