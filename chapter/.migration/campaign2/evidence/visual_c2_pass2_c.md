# Visual regression audit, pass 2, range C (pages 41-60)

DOCX sha256: 2eceeee155fb01dd39e21b8627fcd484eaeaedffa8e465a335a062a12235e1fe
Source: render/c2d/l-41.png .. l-60.png (LibreOffice 24.2, 110 dpi, US Letter). Each page opened individually.
Method: visual inspection only; no files modified apart from this report.

## Per-page table

| Page | Summary | Defects |
|---|---|---|
| 41 | Tail of paragraph; Table 7 (caption above, 4 numeric columns, grouped header, 95% interval rows, Note below); paragraph on equal-FPR contrasts. Page number 41 right-aligned. | Roughly 1.7 in empty at the bottom (next heading carried to p42). Cosmetic. Table minus signs, brackets and alignment are correct. |
| 42 | Level-2 heading "Chronological Evaluation"; Table 8 (two stacked header bands, 8 body rows, Note); text continues. | None. Table fully on one page, caption attached, Note attached. Table 8 has a second header band mid-table (design choice, renders cleanly). |
| 43 | Paragraph tail; Figure 9 caption above, figure (timeline plus forest plot), Note below, body text. | None. Figure undistorted, inside margins, caption and Note adjacent to the figure. |
| 44 | Body text; level-2 heading "Robustness Across Study Conditions" with its paragraphs. | None. |
| 45 | Body text; level-1 centered heading "Discussion and Practical Implications"; paragraph. | None. |
| 46 | Body text; level-2 heading "Interpreting Evidence of Family-Specific Benefit". | None. |
| 47 | Body text; level-2 heading "Choosing Operating Outcomes for Clients". | None. |
| 48 | Body text; level-2 heading "Using the Framework Under Drift". | None. |
| 49 | Body; level-1 centered "Threats to Validity" directly followed by level-2 "Construct and Internal Validity". | None. Stacked headings each have body text beneath them (no orphan). |
| 50 | Body; level-2 "Statistical and Temporal Validity". | None. |
| 51 | Body; level-2 "External and Operational Validity"; level-1 "Future Research Directions". | Small bottom gap (about 3 lines). Cosmetic. |
| 52 | Body; level-1 "Conclusion". | None. |
| 53 | Final two paragraphs of the Conclusion; about 45% of page used, remainder blank. | None. Expected, because References is forced to a new page. |
| 54 | References heading (centered, bold) at top of page. Entries Allix to Ciaramella 2026, hanging indent 0.5 in, double-spaced. | None. Starts on p54 as expected. |
| 55 | References Ciaramella to Hemerik. | Long ICLR URL breaks mid-string across two lines. Cosmetic. Hanging indent and spacing intact. |
| 56 | References Ishfaq to Li X. | Long mlsys URL breaks mid-string. Cosmetic. Hanging indent intact. |
| 57 | References Liu to Patel. | None. |
| 58 | References Pendlebury to Zhang; list ends. | None. |
| 59 | "Key Terms and Definitions" centered heading on a new page; 7 definitions, bold terms, no indent. | See D2 (term order is not alphabetical). |
| 60 | Last 3 definitions; about 30% of page used. | Short last page, not stranded or blank. Cosmetic. |

## Checks with no finding (pages 41-60)
- No corrupted symbols: minus signs (U+2212), en dashes, brackets, accented names (Bissyandé, Hübner, Sebastián, Gálvez, Agüera), and curly apostrophes all render.
- No clipped content or text outside margins. Table 7 and Table 8 right edges align with the text margin. The Figure 9 image stays inside the margins.
- No blank pages. No orphaned headings. No obvious widow or orphan lines at page breaks.
- Page numbers run 41 to 60 sequentially, top right.
- References are alphabetical (spot-checked every entry, including Arp D. 2022 before Arp D. 2014 by second author, Ciaramella pair ordered by third author, Patel pair, Mariconti before McMahan). Hanging indent is consistent at 0.5 in on all 5 reference pages; double-spaced.
- Table and figure captions are single-line, above the object, bold label with italic title. Notes are below the object with an italic "Note." lead.

## DEFECTS

| ID | Severity | Page(s) | Description |
|---|---|---|---|
| D1 | cosmetic | 41 | About 1.7 in of empty space at the page bottom because the "Chronological Evaluation" heading and its 5-line paragraph move together to p42 (keep-with-next, possibly keep-lines). Likely renderer-dependent; Word may fill differently. Not harmful. |
| D2 | minor | 59-60 | Key Terms are not in alphabetical order: Complementary, Controlled, Federated, Locally Unseen, Residual, Own-Domain, Federation-Wide, Nonhidden, Effective Peer Dose, False-Positive, Negative Transfer. Ordering looks logical or as-authored, but IGI glossaries are normally alphabetical. Confirm intent. Not a rendering fault. |
| D3 | cosmetic | 55, 56 | Long URLs (ICLR 2026 hash, mlsys 2020 hash) wrap mid-token. Normal for APA hanging-indent entries. No fix required. |
| D4 | cosmetic | 60 | Last page holds only 3 short definitions (about 30% filled). Acceptable; not blank and not a heading-only page. |
| D5 | renderer-difference | 41, 42, 43 | Note text sits directly under the table bottom rule or figure with no extra gap. This matches the intended "notes below objects" layout, though line-height details may differ slightly in Word. |

No ship-blocking defects found in pages 41-60.
