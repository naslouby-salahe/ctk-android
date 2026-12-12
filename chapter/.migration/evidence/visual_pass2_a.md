# Visual audit pass 2 (post-correction), pages 1-30

Date: 2026-12-12
Pages inspected: 30 (pg-01.png ... pg-30.png, each opened individually at 100 dpi, source /chapter/.migration/rendered/pass3/)
Page-number continuity: 1-30 all present, top right, sequential, no blank pages.

| page | status | finding | severity |
|---|---|---|---|
| 1 | OK | Title/authors/affiliations/abstract/Introduction heading render cleanly; L1 headings centered bold. | - |
| 2 | OK | Clean running text. | - |
| 3 | OK | L2 "Research Questions" left bold; RQ1 block indented with bold lead-in and italic question. ~18% blank at bottom (RQ2 paragraph moved to p4, minor). | low |
| 4 | OK | RQ2-RQ4, numbered list OK. ~15% white at bottom (list item 3 pushed to p5). | low |
| 5 | OK | List items 3-5 clean; body para after list correctly un-indented wrap. | - |
| 6 | OK | Clean. | - |
| 7 | OK | Clean. | - |
| 8 | OK | Clean. ~12% bottom gap, normal widow/orphan behaviour. | - |
| 9 | OK | Clean. | - |
| 10 | OK | Section end; ~20% white at bottom because next L2 heading "Comparing Exposure Designs" starts p11 (heading plus 2 lines would have fit; heading kept with a long paragraph). | low |
| 11 | OK | Heading, paragraphs, "Table 1" callout fine. ~10% bottom gap (Table 1 moved to p12). | low |
| 12 | OK | Table 1: caption directly above (bold label + italic title), top rule, header rule, bottom rule present; 4 columns, no raw \texttt, text wraps only in prose cells (acceptable); note directly below. Follow-on paragraph fits below. Layout good. | - |
| 13 | ISSUE | L1 heading + framework paragraph + L2 + paragraphs fine, but ~22% white gap at bottom before Table 2 (kept together, pushed to p14). Inline math (calligraphic C, H_{s,c}, c in C) is still in Cambria Math (taller glyphs) and visibly increases line spacing on the 2nd-3rd text lines (uneven double spacing). Simple vars s, c plain italic Times (good). | medium (gap), low (math line height) |
| 14 | ISSUE | Table 2 correct (caption above, rules ok, no overflow; row 3 "Exclude every assigned family at every client" abuts the next column almost without gutter). BUT ~38% of page blank below the last paragraph because Figure 1 (kept together with caption/note) moves to p15. Largest white gap in pp.1-30. | high |
| 15 | ISSUE | Figure 1 caption above, figure within margins and readable, note below. Section "Recall Contrasts": display equation (1) renders, number (1) flush right, fraction legible. Inline stats: z_{a,s,c}(x) and "R" etc. are mixed: z is Times italic but tau_{a,s,c}(alpha), T^g_{s,c}, R^g_{a,s}(alpha), r^g_{a,s,c}(alpha) are Cambria Math (different, heavier italic and larger) in same sentence; "instance x" has an upright (non-italic) x; "alpha" plain italic. Inconsistent math fonts on a line. Equation (1) numerator has bold-looking indicator "1{...}" (acceptable). | medium |
| 16 | ISSUE | Equations (2)-(4) centred, numbers right-aligned at margin, superscript labels CTK/pool/total upright, correct. Inline L_s, A_{m,s}, P_{m,s}, F_s, alpha are plain italic Times (first-audit fix confirmed here). ~25% white gap at bottom (next L1 section "Datasets and Controlled-Exposure Study Design" begins p17, page break before L1 heading appears forced or heading+para kept together; gap is larger than needed). Text says "Equation 2" consistently with the numbered display. | low-medium |
| 17 | OK | L1 + L2 headings correct, Table 3 and Figure 2 callouts. ~8% bottom gap. | - |
| 18 | OK | Table 3 (caption above, rules, right-aligned numeric columns, no wrapped numbers, narrower than text width and centred - acceptable) then Figure 2 with caption above and note below; both within margins; text readable. Page full. | - |
| 19 | OK | Clean text, numerals fine. | - |
| 20 | OK | Clean. "frmy" is a plain-Times family name (previously \texttt); plain text now, consistent with hiddad/gappusin elsewhere. | low |
| 21 | OK | Clean. | - |
| 22 | OK | Clean; ~15% bottom gap before L1 "Learning and Evaluation Protocol" which starts p23 (L1 heading pushed, plausible). | low |
| 23 | OK | L1 + L2 headings; Table 4: caption above, header rules, 3 columns, no overflow; only prose cells wrap (e.g. "20 epochs on the pooled sample"), no numeric wraps. Body text after the table slightly looser spacing but same font. | - |
| 24 | OK | Inline mu/2 and mu = 0.1 plain italic. Figure 3 caption above, figure inside margins, note below, readable. | - |
| 25 | OK | Inline "1 - alpha", alpha plain italic; fine. | - |
| 26 | OK | Clean. | - |
| 27 | OK | Inline "p"/"t" italic Times. Run-in bold list items OK; list splits across p27/p28 (acceptable). | - |
| 28 | OK | Hashes 36807f0 and 9bf24e3 and URL set in monospace/plain: hashes render in a light Courier-like font that looks grey and slightly out of place against Times (intentional code font; first-audit raw \texttt text is gone). L1 "Experimental Results" starts bottom with only 3 lines after it (acceptable). | low |
| 29 | ISSUE | Inline statistics p = .00586, p_Holm = .322, p = .00195, t all plain italic Times (fix confirmed). Table 5 caption above and rules present BUT numeric interval cells still WRAP in the three numeric columns: "[9.15, 15.21]", "[8.82, 17.04]", "[6.97, 15.25]", "[-11.81, -4.03]", "[10.09, 15.55]", "[6.63, 14.20]" each break across 2 lines, columns far narrower than the long first column. First-audit "wrapped table cells" NOT resolved for this table. Also the table's Note is detached: table ends at page bottom, Note is on top of p30. | high |
| 30 | ISSUE | Table 5 note orphaned at top of page (separated from its table by page break; must be directly below table). Figure 4 caption above, two-panel figure within margins, readable, note below; text and minus signs fine. | high (detached note) |

## Distinct issues, ranked

1. (high) p29-30: Table 5 interval cells wrap onto two lines in all three numeric columns (columns too narrow while label column is too wide); needs column width rebalance (first column ~2.2 in, three numeric columns ~1.4 in each) so each interval stays on one line.
2. (high) p29/p30: Table 5 note is detached from its table (table ends p29, note starts p30). Needs keep-with-next on the table rows (or keep table+note together) so the note stays directly beneath.
3. (high) p14: ~38% blank at bottom because Figure 1 (figure + caption + note kept together) jumps to p15; combined with p13 ~22% blank (Table 2 pushed). Consider moving Figure 1 callout/float earlier, allowing the figure block to follow Table 2 on p14 (resize figure) or reordering the paragraphs so text fills p13/p14.
4. (medium) p13, p15: remaining inline math objects are still Cambria Math (calligraphic C and H_{s,c} on p13; tau_{a,s,c}(alpha), T^g_{s,c}, R^g_{a,s}(alpha), r^g_{a,s,c}(alpha) on p15). They differ visibly from adjacent plain Times italic (z, x, alpha, c) in the same sentences and enlarge line height. On p15 "instance x" has an upright x. Needs consistent treatment (either all math inline in same style or sub/superscripted ones also converted to italic Times with real sub/superscript runs).
5. (low-medium) p16, p10, p22, p3, p4: 15-25% bottom whitespace from keep-with-next/L1 headings starting a new page (p16 largest ~25%).
6. (low) p28: monospace commit hashes look grey/light and slightly out of place (acceptable as code font).
7. (low) p14 Table 2: column 2 text "Exclude every assigned family at every client" nearly touches column 3 text (tight gutter).

## First-audit issues status (pages 1-30)

- Raw \texttt{...} text: RESOLVED (none visible in pp.1-30; hashes now plain monospace, family names plain).
- Wrapped table cells: PARTLY RESOLVED. Tables 1-4 clean (only prose cells wrap, no numeric wraps). Table 5 (p29) NOT resolved: numeric interval cells wrap.
- Big white gaps before kept-together tables/figures: PARTLY RESOLVED. Gaps remain at p13 (~22%), p14 (~38%) and p16 (~25%); the p14 gap is still unacceptable. Table 3/Figure 2 (p18) and Table 4 (p23) now sit cleanly.
- Inline statistics (p, rho, alpha) in different math font: RESOLVED for p, t, alpha, mu, simple italic variables (Times italic on pp.16, 24, 25, 27, 29). NOT fully resolved for sub/superscripted math (tau, T^g, R^g, r^g, calligraphic C/H) on pp.13 and 15, which remain Cambria Math and mismatch adjacent Times italic.
- Regressions / new defects: Table 5 note detached (p29/p30); x on p15 upright; no missing content, no broken characters, no blank pages, no overflow of margins found; the 4 numbered display equations (1)-(4) render correctly with right-margin numbers on pp.15-16.
