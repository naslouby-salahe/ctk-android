# Visual regression audit, pass 2, pages 1-20

DOCX sha256 2eceeee155fb01dd39e21b8627fcd484eaeaedffa8e465a335a062a12235e1fe
Renders: campaign2/render/c2d/l-01.png .. l-20.png (LibreOffice 24.2, 110 dpi). Every page was opened individually.

## Per-page table

| Page | Summary | Defects |
|---|---|---|
| 1 | Title, subtitle, three authors with superscripts, two affiliations, Abstract, Introduction start. Page number 1 top right. | none |
| 2 | Body text, 4 paragraphs, clean. | none |
| 3 | Body; "Research Questions" heading; RQ1 indented block. | none |
| 4 | RQ2-RQ4 indented; "Contributions and Chapter Organization" heading; numbered list items 1-2. | none (bottom ~4 lines blank: list item 3 moved to p5, normal) |
| 5 | List items 3-5; closing paragraph; "Background and Related Work" heading (centered). | cosmetic: headings at different levels alternate centered/left, which is APA level 1 versus level 2, so as intended |
| 6 | Related-work body; "Android Representations, Labels, and Evaluation" heading. | none |
| 7 | Body. | none |
| 8 | Body; "Federated Learning Under Uneven Threat Coverage" heading. | none |
| 9 | Body, dense prose. | none |
| 10 | Body ends mid-page. About 5 lines blank at the bottom (the heading plus first paragraph of the next section moved to p11). | cosmetic: bottom whitespace, consistent with keep-with-next |
| 11 | "Comparing Exposure Designs" starts the page; 3 paragraphs. Text cites Table 1. About 4 lines blank at the bottom because Table 1 moves to p12. | cosmetic: bottom whitespace (table kept whole) |
| 12 | Table 1 caption (single line, above), 4-column table, Note below, then body. | cosmetic: the Note sits directly against the table's bottom rule with no gap, while other pages leave gaps. Caption, table and note are not separated. Table body is 10pt single-spaced. No awkward split. |
| 13 | Body; centered heading "Complementary Threat Knowledge Framework"; inline math H_{s,c}, c in C. About 3 lines blank at the bottom because Table 2 moves to p14. | cosmetic: a space before the period in "c ∈ C ." (probably the math-run trailing space). cosmetic: bottom whitespace. |
| 14 | Table 2 caption and table; Figure 1 reference; "Recall Contrasts"; Equation (1). Equation (1) renders cleanly. It shows r^g_{a,s,c}(α) = fraction with Σ 1{z>τ} over x ∈ T^g_{s,c}, and the denominator has |T^g_{s,c}| with vertical bars. A trailing period follows the fraction and "(1)" is flush right. No red marks. | minor: "for instance x," has a plain upright x, while the surrounding text and equation use italic math variables. renderer-difference: bracket sizes and italic math glyph spacing differ from Word. |
| 15 | "where R^g..." paragraph; Equations (2), (3), (4) right-numbered, each with a trailing comma or period as appropriate; two follow-on paragraphs. About 3 lines blank at the bottom because the Figure 1 caption and figure move to p16. | renderer-difference: the superscript words "CTK", "pool" and "total" render in italic with letter-spacing ("t o t a l"). It should be upright in Word if an upright-text run was used. cosmetic: lines holding inline math have taller, uneven line spacing (lines 1-2 of the page). renderer-difference: mixed spacing around "=" and "−" in the equations. |
| 16 | Figure 1 caption (above, single line), figure undistorted, Note below, then the "Datasets and Controlled-Exposure Study Design" and "Corpus and Client Construction" headings with body. | none. Figure text is legible; the note is attached. |
| 17 | Body; Table 3 caption and 5-column numeric table (narrower than the text width and centered, numbers right-aligned); "Identity Groups, Partitions, and Target Eligibility" heading. | cosmetic: the Table 3 caption sits directly under the paragraph with no space above it. Table 3 has no Note (probably intended). |
| 18 | Body; Figure 2 caption, figure (flowchart, undistorted), Note below, body. | cosmetic: the caption is tight under the previous paragraph, and the Note sits tight under the figure. No separation. |
| 19 | Body prose only; "frmy" appears as a genuine source word. About 3 lines blank at the bottom (the next heading moved to p20). | none |
| 20 | "Training Samples and Design Extensions" heading, then body. | none |

## DEFECTS list

Ship-blocking: none found.

Minor:
1. p14, "for instance x,": x is upright, not italic. Check the DOCX run; it may be plain text instead of an italic or math run. Compare "z_{a,s,c}(x)" just before it, which is italic.

Cosmetic:
2. p12: the Note below Table 1 has no gap after the bottom rule, unlike the spacing around other captions and notes.
3. p13: a space before the period in "c ∈ C ." (inline math followed by a period).
4. p17 and p18: the Table 3 and Figure 2 captions sit directly under a double-spaced paragraph with no extra spacing, and the Figure 2 Note is flush under the figure. This is consistent with the single-line caption rule but visually tight.
5. Bottom whitespace of about 3-5 lines on pp. 4, 10, 11, 13, 15, 19. It is caused by keep-with-next and keep-together on headings, tables and figures. It is acceptable and there are no large blank gaps.
6. p15: uneven line spacing on lines containing inline math.

Renderer-difference (probably not present in Word):
7. p14-15: the math font and bracket size differ. Upright words in superscripts (CTK, pool, total) render italic and letter-spaced in LibreOffice. Spacing around "=" and "−" in Equations (2)-(4) is inconsistent.

Checks that passed:
- Page numbers 1-20 match the PDF pages (top right).
- No blank pages, no orphaned headings, no widows or orphans.
- No text outside the margins.
- No broken indentation. The RQ blocks and numbered list are indented as intended.
- Figures 1 and 2 are undistorted and each keeps its caption above and its note below.
- Tables 1-3 are not split across pages. Table 1 and Table 2 each keep their caption with the table.
- No red error marks or missing symbols anywhere in pp. 1-20. The Equation (1) requirements (clean fraction, |T^g_{s,c}| bars, trailing period, "(1)" at right) are met.
