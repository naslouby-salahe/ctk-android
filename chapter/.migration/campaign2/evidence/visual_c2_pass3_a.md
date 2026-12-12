# Visual audit c2 pass 3 (A): pages 1-20

- DOCX sha256: f0f3e254dd8441f95ce8feb28cfc1c43a44d6e05d40022149af469a86a37cfb1
- Renderer: Microsoft Word 16, 110 dpi, US Letter (w-NN.png); LibreOffice compat render for equation pages (l-14.png, l-15.png)
- Total pages: 60
- Pages inspected individually (Read tool, one image each): Word w-01..w-20; LibreOffice l-14, l-15
- Source: /home/naslouby/Projects/ctk-android/chapter/.migration/campaign2/render/c2e/

## Per-page table (Word)

| Pg | Content | Defects |
|----|---------|---------|
| 1 | Title, subtitle, 3 authors + 2 affiliations, Abstract, start of Introduction; no. "1" top right | none |
| 2 | Introduction body (4 paragraphs) | none |
| 3 | Intro cont.; Research Questions heading; RQ1 (indented block) | none |
| 4 | RQ2-RQ4; Contributions and Chapter Organization; list items 1-2 | cosmetic: ~2 blank lines at bottom (list item 3 moved to p5), acceptable |
| 5 | List items 3-5; closing paragraph; Background and Related Work heading + first paragraph | minor: paragraph "After reviewing the role of controlled exposure..." after the numbered list has no first-line indent (other body paragraphs are indented) |
| 6 | Background cont.; sub-heading "Android Representations, Labels, and Evaluation"; two paragraphs | none |
| 7 | Body text (labels, timing paragraphs) | none |
| 8 | Body; sub-heading "Federated Learning Under Uneven Threat Coverage" | none |
| 9 | Body (heterogeneity studies) | none |
| 10 | Body, ends paragraph; ~3 blank lines at bottom (next heading kept with next) | none (normal keep-with-next) |
| 11 | Sub-heading "Comparing Exposure Designs", 3 paragraphs | cosmetic: ~2 blank lines at bottom (Table 1 moved intact to p12) |
| 12 | Table 1 (caption "Table 1. ..." above, 10pt single-spaced body), Note below (double-spaced), body | cosmetic: table rows tight, no cell padding; note sits directly under bottom rule (acceptable) |
| 13 | Framework heading + example paragraph; "Targets, Peers, and Exposure Conditions"; inline math C, H_{s,c}, c in C rendered correctly (calligraphic C/H, italic s,c) | none; ~5 blank lines at bottom because Table 2 moved to p14 (acceptable) |
| 14 | Table 2; text; "Recall Contrasts"; inline T^g_{s,c}, H_{s,c}, z_{a,s,c}(x), tau_{a,s,c}(alpha); Equation (1) | see equation check below; minor: "instance x," has an upright (non-italic) x; cosmetic: z_{a,s,c}(x) is Times New Roman italic while tau_{a,s,c}(alpha) is Cambria Math (slight font mismatch); cosmetic: Table 2 columns 2/3 nearly touch in rows "Absent everywhere" and "Full exposure" (little gutter) |
| 15 | Inline R^g_{a,s}(alpha), r^g_{a,s,c}(alpha), T^g_{s,c}, L_s, A_{m,s}, P_{m,s}, F_s; Equations (2)-(4); body | cosmetic: L_s, A_{m,s}, P_{m,s}, F_s are Times New Roman italic (not math font) whereas R, r, T are math font; Eq (4) "=" not aligned with Eqs (2)/(3) (each centred separately); ~2 blank lines at bottom |
| 16 | Figure 1 (caption single line above, "Figure 1. Controlled Exposure and Paired Evaluation"), figure, Note below; Datasets heading; "Corpus and Client Construction" | none; figure undistorted, centred, legible; Figure 1 is first called out on p14 and appears on p16 (cosmetic, p15 bottom holds only 2 blank lines so no real gap) |
| 17 | Body; Table 3 (caption above, body 10pt, thick bottom rule, centred); "Identity Groups, Partitions, and Target Eligibility" | none |
| 18 | Paragraph end; Figure 2 caption above, figure, Note below; body | none; figure undistorted and legible |
| 19 | Body (family labels, thresholds); "frmy" present (genuine) | none; ~3 blank lines at bottom (heading keep-with-next) |
| 20 | "Training Samples and Design Extensions" heading at top; 3 paragraphs | none |

## Equation check

Word (authoritative):
- Eq (1), p14: r^g_{a,s,c}(alpha) = fraction; numerator sum over x in T^g_{s,c} of bold 1{z_{a,s,c}(x) > tau_{a,s,c}(alpha)} (indicator is in the numerator, sum with limit below); denominator |T^g_{s,c}| with clean, thin vertical bars; trailing period present after the fraction; "(1)" right-aligned at the margin. PASS.
- Eqs (2)-(4), p15: Delta^CTK_{m,s} = P_{m,s} - A_{m,s},  /  Delta^pool_{m,s} = A_{m,s} - L_s,  /  Delta^total_{m,s} = P_{m,s} - L_s = Delta^CTK_{m,s} + Delta^pool_{m,s}. with trailing comma/comma/period, upright CTK/pool/total superscripts, numbers (2)(3)(4) at right margin. PASS.
- Inline math present on p13-15: C, H_{s,c}, c in C, T^g_{s,c}, z, tau_{a,s,c}(alpha), R^g_{a,s}(alpha), r^g_{a,s,c}(alpha), L_s, A_{m,s}, P_{m,s} (also F_s). All present; no corrupted symbols, no tofu or question marks.

LibreOffice (l-14, l-15): all equations and inline math present and structurally correct (sum, fraction, bars, superscripts, (1)-(4) at right). Renderer differences only: calligraphic C/H shown as plain italic H, script superscripts rendered italic (CTK/pool/total in italic), spaced-out subscripts, heavier delimiters and bars, larger summation sign, more generous line spacing. No data loss.

## DEFECTS

Ship-blocking: none.

Minor:
1. p5: paragraph "After reviewing the role of controlled exposure..." lacks first-line indent (follows the numbered list; inconsistent with other body paragraphs).
2. p14: "for instance x," the x is upright text rather than italic variable.

Cosmetic:
3. p14/p15: some inline math symbols (z_{a,s,c}(x), L_s, A_{m,s}, P_{m,s}, F_s) are Times New Roman italic while others (tau, R, r, T, H, C) use Cambria Math; slightly different glyph weight/size.
4. p14: Table 2 columns 2 and 3 have almost no gutter in rows "Absent everywhere" and "Full exposure".
5. p15: Eq (4) equals sign not aligned with Eqs (2)/(3).
6. p12: Table 1 rows have no vertical padding (dense); Note directly beneath bottom rule.
7. p4, p11, p13: small blank bands at page bottom from keep-together/keep-with-next of list item, table and table (acceptable, no widows/orphans, no orphaned headings).

Renderer-difference (not defects): LibreOffice script-letter and italic handling in l-14/l-15 as noted above.

Checked and clean: page numbers top right = PDF page on all 20 pages; no blank pages; no orphaned headings; no widows/orphans; margins consistent; captions single-line above objects (Table 1-3, Figure 1-2) with notes below figures/Table 1 double-spaced 12pt; table bodies 10pt single; figures not distorted; no table splits across pages; paragraph indentation consistent except item 1.
