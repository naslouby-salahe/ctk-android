# Visual audit pass 2 (post-correction), part B: pages 31-59

Date: 2026-12-12
Pages inspected: 29 (31-59), each image opened individually.

| page | status | finding | severity |
|---|---|---|---|
| 31 | OK | L2 heading left bold OK; inline stats plain; page no. OK. ~10% white at foot (normal widow control). | - |
| 32 | OK | Prose only; ~12% white at foot because Figure 5 (kept together) starts next page. | low |
| 33 | OK | Figure 5: caption above, note below, within margins, legible; no raw markup. | - |
| 34 | OK | Table 6: rules present, caption above, note below, no wrapped numeric cells. Header "Worst Nonhidden" crowded (adjacent column labels nearly touch). ~10% foot white. | low |
| 35 | OK | Prose, minus signs and brackets render correctly. | - |
| 36 | OK | Figure 6 caption/note correct, 3 panels legible, within margins. L2 heading OK. | - |
| 37 | OK | Italic rho (rho = .408) renders in Times italic (first-audit math-font issue resolved here). | - |
| 38 | ISSUE | Figure 7 + note, then one short section; ~25% of page blank at foot because Figure 8 (kept-together) moved to p39. | medium |
| 39 | OK | Figure 8: caption above, note below, legible; x-axis tick labels "0 10 25" tightly packed inside figure (image-intrinsic). | low |
| 40 | OK | Prose; L2 heading OK. | - |
| 41 | ISSUE | Table 7 interval cells still wrap onto two lines ("[3.56, / 10.54]", "[-2.55, / 1.53]", all four numeric columns, all three interval rows). First-audit wrapped-cell defect NOT fixed. Brackets split across lines, row heights doubled. | high |
| 42 | OK | Table 8: two stacked panels with repeated header, rules OK, no wrapping; caption above, note below. Inline p = .01367 plain italic. | - |
| 43 | OK | Figure 9 caption above, note below, within margins. | - |
| 44 | OK | Prose; L2 heading OK. | - |
| 45 | OK | L1 "Discussion and Practical Implications" centered bold. ~12% white at foot (next page begins with something kept together). | low |
| 46 | OK | L2 heading at page top; prose only. | - |
| 47 | OK | L2 heading OK; ~8% foot white. | - |
| 48 | OK | L2 heading OK, prose. | - |
| 49 | OK | L1 centered bold "Threats to Validity", L2 left bold below; citations render (Sebastian & Caballero with accent). | - |
| 50 | OK | Italic t in "paired t tests" plain italic Times (first-audit fix confirmed). Citations OK. | - |
| 51 | OK | L1 "Future Research Directions" centered bold. | - |
| 52 | OK | "Conclusion" L1 centered; ~14% foot white (end of section flows to next page, acceptable). | low |
| 53 | OK | "AI Assistance Disclosure" and "References" centered bold; References starts mid-page, not on a new page (APA prefers new page). Hanging indent correct (first line flush, continuation indented ~0.5 in). | low |
| 54 | OK | Hanging indents consistent, DOIs/URLs inside margins, italics correct. | - |
| 55 | OK | Long Haque URL wraps mid-token at right margin but within margins; hanging indent consistent; accents render. | low |
| 56 | OK | Hanging indents consistent; long mlsys URL breaks mid-token but stays in margin; ~15% foot white (paragraph-end, acceptable). | low |
| 57 | OK | Hanging indents consistent; italics correct; accents render. | - |
| 58 | OK | Reference list ends; "Key Terms and Definitions" L1 centered bold, bold run-in terms. Italic E109.A volume formatting fine. | - |
| 59 | OK | Key terms continue; final page ends ~80% down, no stray blank page after. Terms are not in alphabetical order (CTK, Controlled Exposure, Federated Learning, Locally Unseen..., Residual..., Own-Domain..., Federation-Wide..., Nonhidden..., Effective Peer Dose, False-Positive Rate, Negative Transfer). | low |

Page-number continuity: 31 through 59 sequential, top right, no gaps or duplicate pages. No blank pages. No boxes/'?'/missing Greek or minus signs anywhere (minus signs and rho render properly). No raw \texttt text seen on pages 31-59.

## Summary of distinct issues (ranked)

1. HIGH, p41: Table 7 "95% interval" cells in all four numeric columns still wrap onto two lines (bracket opens on one line, closes on next; e.g. "[3.56, / 10.54]"). Columns were not widened enough (or no-wrap not applied). Same defect as first audit, unresolved.
2. MEDIUM, p38 (with p39): ~25% blank at foot of p38 because Figure 8 (kept together with caption/note) moves to p39. Smaller than before but still visible.
3. LOW, p32 (~12%), p45 (~12%), p52/p56 (~14%): modest white at page foot before kept-together blocks or section ends; acceptable.
4. LOW, p34: Table 6 header "Worst" / "Nonhidden" labels nearly touch (cramped column boundary).
5. LOW, p39: Figure 8 x-axis ticks "0 10 25" crowded (inside the raster image).
6. LOW, p53: References begin mid-page after AI disclosure, not on a new page.
7. LOW, p55-56: long URLs break mid-token at right margin (acceptable APA practice).
8. LOW, p58-59: key terms not alphabetical.

## First-audit issues status (pages 31-59)

- Raw \texttt{...} text: RESOLVED (none seen on pp. 31-59).
- Wrapped Table 7 interval cells (p41): NOT RESOLVED.
- Wrapped Table 5 interval cells: Table 5 is outside pages 31-59 (not assessed here).
- Big white gaps before kept-together tables/figures: MOSTLY RESOLVED (worst remaining 25% on p38; others <=14%).
- Inline statistics font (rho p37, p p42, t p50): RESOLVED (plain italic Times).
- Tables 6 and 8: clean, caption-above/note-below, rules present. Figures 5-9: all within margins, captions above, notes below, legible.
