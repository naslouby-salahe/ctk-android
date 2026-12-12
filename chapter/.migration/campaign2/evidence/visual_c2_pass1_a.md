# Visual audit c2 pass 1 (A): pages 1-20

DOCX sha256 5b85acf2e311ce448d69ae01faae62a21d8c9dbab9a18a9a9b1732be7d7756f8
Source: render/c2a/w-01.png .. w-20.png (Word render, 110 dpi). Each page opened individually; pages 14 and 15 additionally cropped and enlarged 2x.
Page number (top right) equals PDF page on all 20 pages. No blank pages, no text outside margins, no red marks or missing-glyph boxes anywhere in the range.

## Per-page table

| Page | Content | Defects |
|---|---|---|
| 1 | Title, subtitle, three authors with affiliations, Abstract, start of Introduction | None. |
| 2 | Introduction (coverage, federated heterogeneity, start of CTK-Android arms paragraph) | None. |
| 3 | End of Introduction, "Research Questions" heading, RQ1 | None. About 1 line of slack at the bottom (RQ2 not split); fine. |
| 4 | RQ2-RQ4, "Contributions and Chapter Organization" heading, numbered items 1-2 | Cosmetic: about 2 lines of empty space at the bottom although item 3 (4 lines) could have split 2/2. Likely keep-lines-together. |
| 5 | Items 3-5, chapter-organization paragraph, "Background and Related Work" heading and first paragraph | None. Numbered list hanging indent is clean. |
| 6 | "Android Representations, Labels, and Evaluation" subsection | None. |
| 7 | Labels, sampling and timing paragraphs | None. |
| 8 | "Federated Learning Under Uneven Threat Coverage" heading and text | None. |
| 9 | Client heterogeneity and drift literature | None. |
| 10 | End of the drift/LiM paragraphs | Cosmetic: roughly 3-4 lines blank at the bottom. The next heading "Comparing Exposure Designs" moved to p.11 (heading keep-with-next), so this is expected behavior, not an orphan. |
| 11 | "Comparing Exposure Designs" (CELEST, CyberForce, leave-one-family-out) | Cosmetic: about 2 lines blank at the bottom. Table 1 is first cited here and appears on the next page. |
| 12 | Table 1 (caption above, 4 columns, 6 rows, booktabs-style rules), Note, then body text | Table not split, caption attached, note attached. Cosmetic: the Note sits tight under the bottom rule (no gap). Table cell text is single-spaced and the table spans the full text width; acceptable. |
| 13 | End of the previous paragraph, "Complementary Threat Knowledge Framework" heading, worked example, "Targets, Peers, and Exposure Conditions", set notation (script C, script H sub s,c) | None. Math glyphs are clean. About 2 lines blank at the bottom because Table 2 (caption keep-with-next) moves to p.14. |
| 14 | Table 2 (caption above, 4 rows), Figure 1 reference text, "Recall Contrasts", Equation (1) | Equation (1) verified in detail below. Cosmetic: inline math (T^g_{s,c}, z_{a,s,c}(x), tau) is Cambria Math while the surrounding italics (z, x, c) are Times. The "x" in "for instance x" is upright, not italic. |
| 15 | Text after (1), Equations (2)-(4), explanation paragraphs | Equations (2)-(4) are clean (see below). Minor: the text begins "where R^g_{a,s}(alpha) is the average of r..." but Equation (1) on the previous page defines only r, so "where R" reads as if (1) defined R (R has no equation). Cosmetic: about 1-2 lines blank at the bottom. |
| 16 | Figure 1 (caption above), Note, "Datasets and Controlled-Exposure Study Design" heading, "Corpus and Client Construction" | Figure is undistorted, within margins, centered, legible, with caption and note attached. Cosmetic: the figure's internal text is fairly small and slightly soft at this resolution. |
| 17 | Corpus text, Table 3 (caption above, 5 data rows plus Total), "Identity Groups, Partitions, and Target Eligibility" | Table 3 intact, right-aligned numerals, centered and narrower than the text block (fine). Cosmetic: the Table 3 caption follows the paragraph with no extra spacing. |
| 18 | Paragraph carry-over, Figure 2 (caption above, flow diagram), Note, partition text | Figure complete and undistorted; caption and note attached. None otherwise. |
| 19 | Partition numbers, family-label and eligibility text | **Corrupted word: "All 1,921 rows for frmy fit a single identity component"** (probable damaged "family"/other word). Cosmetic: about 2 lines blank at the bottom. |
| 20 | "Training Samples and Design Extensions" heading and text | None. Heading is not orphaned. |

## Equation pages in detail

Page 14, Equation (1) (enlarged crop checked):
- Left side: r with superscript g and subscript a,s,c, followed by (alpha), then "=".
- Fraction: the numerator is "Sigma over x in T^g_{s,c}" (the limits sit as a subscript beside the Sigma, not underneath), then a bold "1" and the indicator in braces, `{z_{a,s,c}(x) > tau_{a,s,c}(alpha)}`.
- Denominator is |T^g_{s,c}| with a clean pair of vertical bars (no corrupted or doubled bars; both bars are the same height).
- A period follows the fraction, and the number "(1)" is right-aligned at the margin.
- No clipping, no red marks, no missing glyphs.
- Cosmetic: the fraction is rendered fairly small (script-size numerator and denominator), and the bold "1" is visually heavier than the rest. This is acceptable.

Page 15, Equations (2)-(4):
- (2) Delta^CTK_{m,s} = P_{m,s} - A_{m,s},
- (3) Delta^pool_{m,s} = A_{m,s} - L_s,
- (4) Delta^total_{m,s} = P_{m,s} - L_s = Delta^CTK_{m,s} + Delta^pool_{m,s}.
- Numbers (2), (3), (4) are right-aligned at the margin, and the trailing comma, comma and period are present.
- No clipping or glyph corruption.
- Cosmetic: the three equations are centered individually rather than aligned at "=" (the "=" in (4) sits left of the "=" in (2)/(3)). Commas after (2)/(3) are small and low.
- Inline math on p.15 (R^g_{a,s}(alpha), r^g_{a,s,c}(alpha), T^g_{s,c}, L_s, A_{m,s}, P_{m,s}, F_s) renders without defects. The Cambria Math versus Times italic mixture is again visible.

## DEFECTS

| Severity | Page | Description |
|---|---|---|
| ship-blocking | 19 | Corrupted word in the sentence "All 1,921 rows for frmy fit a single identity component" ("frmy"). Looks like a text-damage or edit artifact; needs the source-text correction. |
| minor | 15 (links to 14) | "where R^g_{a,s}(alpha) is the average of r..." follows Equation (1), which defines only r; R is never given an equation. Either add the definition of R as an equation or reword "where" to "Let R ... denote". |
| cosmetic | 14, 15 | Inline math fonts (Cambria Math) differ from the surrounding Times italics, and "x" in "for instance x" is upright. |
| cosmetic | 15 | Equations (2)-(4) are not aligned at "="; trailing commas are tiny. |
| cosmetic | 14 | Equation (1): Sigma limits placed beside rather than below Sigma; fraction rendered small; bold indicator "1" heavier than the surroundings. Verified legible and not corrupted. |
| cosmetic | 4, 10, 11, 13, 19 | Bottom-of-page white space of 2-4 lines caused by keep-with-next or keep-together settings (p.10: heading "Comparing Exposure Designs" pushed to p.11; p.13: Table 2 pushed to p.14; p.4: list item 3 not split). No orphaned heading found. |
| cosmetic | 12, 17 | Table 1 Note touches the table bottom rule; Table 3 caption follows body text with no spacing. |
| cosmetic | 16 | Figure 1 internal text small and slightly soft at 110 dpi (readable). |

No widows or orphans of concern, no detached captions or notes, no awkward table splits, no distorted figures were found in pages 1-20. Reference-list indentation is out of this range (pages 1-20 contain no references).
