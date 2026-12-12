# Visual audit pass 4, part A (pages 1-30)

Date: 2026-12-12. Source: rendered/pass6/pg-01..pg-30.png. Pages inspected: 30.

## Per-page notes

| Pg | Status | Finding | Sev |
|---|---|---|---|
| 1 | OK | Title block, authors with superscript affiliations, Abstract, Introduction heading; page number "1" top right. | - |
| 2 | OK | Body text only, clean. | - |
| 3 | OK | Italic key terms render; "Research Questions" left-aligned bold subheading, RQ1 indented block. | - |
| 4 | OK | RQ2-RQ4, numbered list item 1-2. ~15% bottom gap (list item 3 moved to next page). | low |
| 5 | OK | List items 3-5, section heading "Background and Related Work" centered bold. | - |
| 6 | OK | Subheading present with following text (not stranded). | - |
| 7 | OK | Body only. | - |
| 8 | OK | Subheading with text beneath. | - |
| 9 | OK | Body only. | - |
| 10 | OK | Section text ends ~11% above bottom margin (next page opens with a subheading); acceptable. | low |
| 11 | OK | Heading "Comparing Exposure Designs" + text; ~13% bottom gap before Table 1 (kept-together float; known class). Text refers to Table 1. | known |
| 12 | OK | Table 1: caption directly above (bold "Table 1." + italic title), top/header/bottom rules present, 4 columns, no numeric wrapping, Note directly below on same page. Following text continues. | - |
| 13 | OK | LAST CHANGE CHECKED: "target client c in C." - full stop sits immediately after the calligraphic C with no gap and no stray extra period; inline math (C, H_{s,c}, c, s) renders correctly in Cambria Math (known font). Slightly taller line above/below math (subscript) - negligible. Page ends ~16% early before Table 2 (known float gap). | known |
| 14 | OK | Table 2: caption above, rules present, 3 columns, no wrapping of numbers; columns 2 and 3 are tight (about 8 px gap between "...at every client" and "Collaboration without...") but legible. Display Eq. (1) with right-margin number (1), fraction, trailing period, renders cleanly. Inline "instance x" is upright whereas other variables are italic. | low |
| 15 | OK | Eqs. (2), (3), (4) centered, numbers right-aligned at margin, superscript/subscript labels (CTK, pool, total) correct, trailing comma/comma/period present, no overlap. Following paragraph sits close under Eq. (4) (acceptable). Italic Times variables (L_s, A_m,s, P_m,s) in running text next to Cambria Math equations (known font difference). | known |
| 16 | OK | Figure 1 within margins, text in artwork readable; caption above, Note directly below on same page. Heading "Datasets and Controlled-Exposure Study Design" and sub-heading followed by text (not stranded). | - |
| 17 | OK | Table 3: caption above, right-aligned numbers, no wrapping, total row separated by rule. Subheading followed by 5 lines (not stranded). | - |
| 18 | OK | Figure 2 within margins, caption above, Note below on same page; readable. | - |
| 19 | OK | Body only. "frmy" is a real family label (confirmed in source), not a typo. | - |
| 20 | OK | Body only; ~8% bottom space. | - |
| 21 | OK | Body; sub-heading "Chronological Evaluation" followed by text. | - |
| 22 | OK | Heading "Learning and Evaluation Protocol" (centered, level 2) then bold left subheading (level 3) - consistent with other sections. | - |
| 23 | OK | Table 4: caption above, rules, 3 columns, last column fits margin ("FedAvg schedule, strength 0.1" ends flush at right edge but inside). Page has ~18% bottom gap before Figure 3 (kept-together float; known). | known |
| 24 | OK | Figure 3 within margins; arrowhead overlap at Aggregate node is the known artwork issue. Caption above, Note below same page. | known |
| 25 | OK | Subheading + text; inline "1 - alpha" minus renders correctly. | - |
| 26 | OK | Body; subheading followed by text. | - |
| 27 | OK | Four bold run-in-label indented items render consistently. | - |
| 28 | OK | Reproducibility: monospace commit hashes (intentional), plain-text URL (not hyperlinked/underlined) - consistent; section heading "Experimental Results" centered. | low |
| 29 | OK | Table 5: caption above, 4 columns, right-aligned numerics with correct minus signs and intervals not wrapping, indented sub-rows, Note below same page. | - |
| 30 | OK | Figure 4 within margins, readable, caption above, Note below same page. Page numbers 1-30 continuous and correctly right-aligned throughout. | - |

## Ranked distinct issues (pages 1-30)

1. (low) Pages 4, 11, 13, 23: bottom white gaps of about 11-20% before kept-together lists/tables/figures; same class as the known accepted gaps (p4 gap is from a 3-line list item moving to the next page and is only ~15%).
2. (low) Page 14: Table 2 columns 2 and 3 are tight (about 8 px gutter); still legible, no overlap.
3. (low) Page 14: inline "instance x" is set upright while other variables are italic.
4. (low) Page 13: lines containing subscripted inline math (H_{s,c}) are marginally taller than neighbouring lines; negligible.
5. (known) Cambria Math inside equation objects (pp. 13-15); Figure 3 arrowhead overlap (p. 24); float-related bottom gaps (pp. 11, 13, 23).

Last-change check (p. 13): the full stop after the inline "c in C" equation sits flush against the calligraphic C inside the equation object, no spurious space, no doubled period, no orphaned period at a line start. PASS.

No raw LaTeX, placeholders, broken glyphs, missing minus/Greek, clipped figures, captions detached from tables/figures, stranded headings, text beyond margins, or blank pages found on pages 1-30. All four numbered display equations (pp. 14-15) show right-margin numbers (1)-(4).

Pages inspected: 30 of 30.

SHIP-BLOCKING defects: none
