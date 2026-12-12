# Visual audit, pass 4, auditor B: pages 21-40

- DOCX sha256: 71a4d9e8eb4a51f5d662f07328339875d1f363e886f4ec50672604b796b01e23
- Renderer: Microsoft Word 16, 110 dpi, US Letter (campaign2/render/c2g/w-NN.png)
- Pages inspected individually (Read tool, no montages): 21-40 (20 pages)
- Page numbers: all 20 pages show the correct PDF page number (21..40) at top right.

## Per-page table

| Page | Content | Result |
|---|---|---|
| 21 | body, L2 heading "Chronological Evaluation" | OK |
| 22 | body, L1 centered heading, L2 heading | OK |
| 23 | text, Table 4, text; ~95 px blank at foot (Fig. 3 moved on) | Table 4 cell wraps (D1); otherwise OK |
| 24 | Figure 3 caption, figure, Note, text | OK (labels legible); caption-to-figure gap 25 px (see D2) |
| 25 | L2 heading, body | OK |
| 26 | body, L2 heading | OK |
| 27 | body, four run-in indented paragraphs | OK |
| 28 | L2 heading, body, centered L1 heading, body; hashes in monospace | OK (D5) |
| 29 | L2 heading, text, Table 5, Note, text | OK; Note gap above is small but consistent with p35 |
| 30 | text, Figure 4 caption, figure, Note, text | OK; gap caption-to-figure ~35 px |
| 31 | body, L2 heading | OK |
| 32 | body | OK |
| 33 | text, Figure 5 caption, figure, Note, text | Large caption-to-figure gap (D2) |
| 34 | body, L2 heading; ~70-100 px blank at foot (Table 6 kept together) | OK |
| 35 | text, Table 6 (spanner headers), Note, text | OK (D4) |
| 36 | Figure 6, Note, L2 heading, text | OK |
| 37 | body only | OK |
| 38 | Figure 7, Note, L2 heading, text | Larger caption-to-figure gap (D2) |
| 39 | Figure 8, Note, text | Larger caption-to-figure gap (D2); axis ticks tight (D3) |
| 40 | body, L2 heading | OK |

No clipped tables or figures, no orphan headings, no widow/orphan lines, no caption/note separation, no rules running together, no distorted figures found in this range.

## DEFECTS

### Ship-blocking
None (no clipping, wrong page numbers, orphaned headings or caption/note separation).

### Minor (should fix; author criterion "wrapped single words inside table cells")
- D1. Page 23, Table 4, column 3 ("Schedule or scoring rule") is too narrow while column 1 ("Learner") has wide empty space. This produces single-token wraps inside cells:
  - "20 epochs on the pooled / sample"
  - "FedAvg schedule, strength / 0.1"
  - "Two additional epochs per / client"
  - "Equal weights, followed by / calibration"
  - plus a 2-word wrap "20 rounds, two local epochs / per round".
  Column 2 also wraps (two lines) in three rows. Fix: reduce col 1 width, widen col 3, so each cell fits on one line or at least has no one-word last line.

### Cosmetic
- D2. Caption-to-figure gap is inconsistent across figures: about 25 px (Fig. 3, p24), 30-35 px (Figs. 4, 6; p30, p36), versus about 55-70 px (Figs. 5, 7, 8; p33, p38, p39). It looks like white padding at the top of those figure images. Fig. 5 (p33) is the largest.
- D3. Figure 8 (p39): x-axis tick labels "0 10 25" at the left of each panel sit very close together (legible, not overlapping). Plot content, so noted only.
- D4. Table 6 (p35): the "Recall (%)" spanner rule ends about at the right edge of the "Nonhidden" header, and the Nonhidden column is spaced wider than Fed./Own/Worst. Looks intentional and acceptable; mention only for uniform column spacing.
- D5. Page 28: commit hashes set in Courier look visibly larger and lighter than the Times body, slightly uneven line texture. Acceptable.
- D6. Pages 23, 34 have 70-100 px extra blank at the foot (keep-with-next on a figure/table); normal, not a defect.

Overall for pages 21-40: one real table-wrapping issue (D1) plus cosmetic figure padding inconsistency (D2).
