# Visual audit c2 pass 4 (part c): pages 41-60

- Audited DOCX sha256 (as specified by caller): 71a4d9e8eb4a51f5d662f07328339875d1f363e886f4ec50672604b796b01e23
  - Verified: render/c2g/docx.sha256 records this hash for campaign2/staging/c2g.docx. The renders (w-NN.png, 17:38) were made from that file.
  - NOTE: /home/naslouby/Projects/ctk-android/chapter/CTK-Android_Chapter.docx currently has a different hash (f0f3e254dd8441f95ce8feb28cfc1c43a44d6e05d40022149af469a86a37cfb1, mtime 17:18, i.e. older than the renders). The audited file is the staging c2g.docx, not the file now in chapter/. If c2g is meant to be the shipped file it still has to be promoted.
- Renderer: Microsoft Word 16 (c2g_word.pdf), PNG 110 dpi, US Letter, w-41..w-60 each opened individually with Read.
- Pages inspected: 41-60 (20 of 20).

## Per-page table

| Page | Content | Verdict |
|---|---|---|
| 41 | Body; Table 7 (caption above, 3-level spanner header, 95% interval sub-rows, Note below) | Clean. Spanner rules separate, no wrapped cells, no clipping. |
| 42 | Body; H2 "Chronological Evaluation"; Table 8 (caption above, two stacked header blocks, Note below) | Clean. Bottom gap is widow/orphan or keep-lines driven (next para cannot fit 2 lines). |
| 43 | Body; Figure 9 (caption above, Note below) | Clean. Figure centered, caption-figure-note intact on one page. |
| 44 | Body; H2 "Robustness Across Study Conditions" | Clean. |
| 45 | Body; H1 "Discussion and Practical Implications" mid-page with 3 lines under it | Clean. |
| 46 | Body; H3-style heading "Interpreting Evidence of Family-Specific Benefit" | Clean. |
| 47 | Body; H2 "Choosing Operating Outcomes for Clients" | Clean. Bottom gap is normal widow control. |
| 48 | Body; H2 "Using the Framework Under Drift" | Clean. |
| 49 | Body; H1 "Threats to Validity"; H2 "Construct and Internal Validity" | Clean. |
| 50 | Body; H2 "Statistical and Temporal Validity" | Clean. |
| 51 | Body; H2 "External and Operational Validity" | Clean. Gap at bottom is legitimate (next H1 + 2 lines does not fit). |
| 52 | H1 "Future Research Directions" at top; H1 "Conclusion" with 2 lines under it | Clean. |
| 53 | Conclusion end | Clean. |
| 54 | References heading at top of new page, 6 entries | Clean. Heading centered bold; 0.5 in hanging indent correct; double-spaced. |
| 55 | 6 entries (Ciaramella 2nd .. Hemerik) | Clean apart from one long-URL break (see cosmetic C1). |
| 56 | 7 entries (Ishfaq .. Li X.) | Clean apart from one long-URL break (C1). |
| 57 | 6 entries (Liu .. Patel 2nd) | Clean. |
| 58 | 6 entries (Pendlebury .. Zhang) | Clean. List ends here; gap before next page is intentional (Key Terms new page). |
| 59 | Key Terms and Definitions heading + 8 terms | Clean visually. |
| 60 | 3 terms (Effective Peer Dose, False-Positive Rate, Negative Transfer), rest of page empty | Clean (end of document). |

Checks that passed
- Page numbers run 41..60 sequentially, top right, correct.
- References count: 6+6+7+6+6 = 31 entries. Alphabetical order verified (Arp Q. before Arp S.; Augello 2025 before 2026; Ciaramella ...Peluso before ...Santone; Li T. before Li X. before Liu; Patel ...Beg before ...Haripriya). Hanging indents are uniform on every entry.
- Key terms: 8 on p59 plus 3 on p60 = 11.
- Tables 7 and 8: captions single-line above, notes below at body size and double-spaced, body text small single-spaced with padded cells, no single words wrapped into cells, no clipped columns, header spanner rules do not run together (Table 7 left and right spanners have a visible gap), top, mid and bottom rules present.
- Figure 9: caption above on the same page, figure centered, note below on the same page, legend and axis labels legible.
- No orphan headings (every heading has at least 2 lines under it on the same page), no one-line widows or orphans, no broken heading hierarchy.

## DEFECTS

Ship-blocking: none found in pages 41-60.

Minor
- M1. Provenance mismatch, not a visual defect. The deliverable file chapter/CTK-Android_Chapter.docx (f0f3e254...) is not the audited c2g.docx (71a4d9e8...). If the audited file is the intended final, promote it before shipping and re-hash.

Cosmetic
- C1. Long DOI/URL hashes in references break mid-string at the right margin (p55 Haque et al. ICLR URL "...4169c7 / c81-Abstract-Conference.html"; p56 Li, Sahu et al. MLSys URL "...6477d9 / 475ba0c-Abstract.html"). This is unavoidable for unbroken URLs and the lines still stay inside the margin. Optional: none required.
- C2. Key Terms (p59-60) are not in alphabetical order (CTK, Controlled Exposure, Federated Learning, Locally Unseen..., Residual..., Own-Domain..., Federation-Wide..., Nonhidden..., Effective Peer Dose, False-Positive Rate, Negative Transfer). It looks like a thematic order. IGI does not require alphabetical order, so this is optional.
- C3. Key Term definition style is inconsistent. "Federation-Wide Unseen Recall" restates the term at the start of its definition ("Federation-wide unseen recall is the recall..."). "False-Positive Rate" and "Negative Transfer" open with a bare noun phrase ("Proportion of...", "Increased number of..."). Others open with "The...". Wording only.
- C4. Terminology: "wide-static" (hyphenated, p44 "wide-static FedAvg", "Wide-static's") against "wide static" elsewhere (p42 Table 8, p48 "wide static features"). Compound-modifier hyphenation is inconsistent. Optional.
