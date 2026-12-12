# Visual audit pass 1, part A (pages 1-30)

Date: 2026-12-12
Pages inspected: 30 (all of 1-30)

| page | status | finding | severity |
|---|---|---|---|
| 1 | OK | Title block, authors, affiliations, Abstract (L1 centered bold), Introduction start. Page number "1" top right. | - |
| 2 | OK | Body text only. | - |
| 3 | OK | "Research Questions" L2 left bold; RQ1 block indented, italic question. Small gap at bottom (widow/orphan control). | - |
| 4 | OK | RQ2-RQ4, "Contributions and Chapter Organization" L2, numbered list items 1-2. ~3 blank lines at page bottom (list item 3 pushed to next page by keep-lines). | low |
| 5 | OK | List 3-5, "Background and Related Work" L1 centered. | - |
| 6 | OK | L2 heading "Android Representations, Labels, and Evaluation". | - |
| 7 | OK | Body text only. | - |
| 8 | OK | L2 "Federated Learning Under Uneven Threat Coverage". | - |
| 9 | OK | Body only. | - |
| 10 | ISSUE | Section ends mid-page; ~5 blank lines at bottom (next heading carried to p.11). Acceptable but visible gap. | low |
| 11 | ISSUE | Large white gap (about 40% of page) after last paragraph because Table 1 (full-width, kept together) was pushed to p.12. Paragraph even says "summarized in Table 1" and the table is on the next page. | medium |
| 12 | OK | Table 1: caption above (bold "Table 1." + italic title), top/mid/bottom rules present, 4 columns legible, Note directly below. Table text slightly smaller than body (intended). | - |
| 13 | OK | "Complementary Threat Knowledge Framework" L1 centered; L2 "Targets, Peers, and Exposure Conditions". Inline math (script C, script H_{s,c}, c in C) renders correctly. | - |
| 14 | ISSUE | Roughly 50% of page blank below the intro to Figure 1, because Figure 1 (kept with caption) moves to p.15. Table 2 renders fine (caption above, rules, 3 columns). | medium |
| 15 | OK | Figure 1 with caption above ("Figure 1." bold + italic title), figure inside margins, text inside figure legible at 100 dpi (small); Note directly below. Inline math (T^g_{s,c}, H_{s,c}) OK. "Section 6" cross-reference in text (verify target number). | low |
| 16 | ISSUE | Eq. (1) fraction with sum/indicator, numbers (1)-(4) right-aligned at margin, Greek/script glyphs OK. Eq. (4) has almost no spacing before the following paragraph ("All means of differences...") - text touches the equation block. Also "instance x" and "arm a" have the variable x set upright (non-math) while "a" is math italic. | low |
| 17 | OK | L1 "Datasets and Controlled-Exposure Study Design", L2 "Corpus and Client Construction". | - |
| 18 | OK | Table 3 (numbers right-aligned, header rule, total row separated by rule), Figure 2 below it with caption above, Note below. Both fit on page. Caption/note spacing fine. | - |
| 19 | OK | Body text only. | - |
| 20 | ISSUE | "All 1,921 rows for frmy fit..." - family name "frmy" is set in plain roman text, reads as a typo (earlier baseline used monospace). Content matches LaTeX source. | low |
| 21 | OK | Body text only; "Chronological Evaluation" L2 not stranded (followed by 2 lines). | - |
| 22 | OK | Body text only. | - |
| 23 | OK | L1 "Learning and Evaluation Protocol", L2 "Learners and Training Schedule". Table 4: caption above, rules present, 3 columns; last column text ("FedAvg schedule, strength 0.1") runs right up to the margin but does not overflow. | - |
| 24 | OK | Figure 3 with caption above, Note below, within margins; inline math (mu/2, mu = 0.1) OK. Arrowheads converging on "Aggregate" box overlap slightly inside the figure image (cosmetic, in artwork). | low |
| 25 | OK | L2 "Thresholds and Evaluation Populations"; inline math (1 - alpha, alpha) renders correctly with minus sign. | - |
| 26 | OK | L2 "Paired Inference and Evidence Status" at page bottom has 2 lines of text beneath it (not stranded). | - |
| 27 | ISSUE | Bold run-in paragraphs (Original confirmatory evidence / Confirmatory sensitivities) are indented block-style; ~4 blank lines at bottom because next run-in item moved to p.28. Inline math italic "t" in Cambria Math differs from Times body font. | low |
| 28 | ISSUE | RAW LaTeX LEAKED INTO TEXT: "archived as part of \texttt{36807f0}, generated using ... revisions, both \texttt{9bf24e3}." Commands should have been converted to monospace/plain hashes. Also ~15% blank at bottom (next L1 heading starts p.29, acceptable). Bare URL (https://github.com/...) is plain text, fine. | high |
| 29 | ISSUE | L1 "Experimental Results" at top. About 30% of the page blank at bottom: Table 5 (referenced in text as "Table 5") is pushed to p.30 with its caption. Inline stats (p = .00586, p_Holm = .322, t) are in Cambria Math italic, visibly different from Times New Roman body. | medium |
| 30 | ISSUE | Table 5: in the "CTK (pp)" column the last interval "[10.09, 15.55]" wraps onto two lines ("[10.09," / "15.55]") because the column is too narrow, while same-row intervals in other columns fit on one line. Minus signs render correctly. Figure 4 (two panels) with caption above and Note below is clean and inside margins. | medium |

## Summary of distinct issues (ranked)

1. HIGH - p.28: unconverted LaTeX `\texttt{36807f0}` and `\texttt{9bf24e3}` appear literally in the Reproducibility paragraph.
2. MEDIUM - p.30: Table 5 CTK column too narrow; "[10.09, 15.55]" wraps to two lines.
3. MEDIUM - p.11 (~40% blank, before Table 1 on p.12), p.14 (~50% blank, before Figure 1 on p.15), p.29 (~30% blank, before Table 5 on p.30): large white gaps from floats/tables kept whole and moved to the next page; text referencing the object appears on the preceding page. Consider moving the float earlier/later or allowing text to flow around.
4. LOW - Inline statistical/math symbols (p, t, p_Holm, alpha, mu) use Cambria Math, visibly different from Times New Roman text (pp.16, 24, 25, 27, 29).
5. LOW - p.20: family name "frmy" rendered as plain roman text, reads like a typo (source LaTeX had no special markup in the current version; baseline used monospace).
6. LOW - p.16: Eq. (4) has no space after it before the next paragraph; variable "x" and "arm a" in running text partly non-italic/inconsistent with math italic.
7. LOW - pp.4, 10, 27: 3-5 blank lines at page bottom due to keep-with-next/keep-lines; acceptable.
8. LOW - p.24: arrowheads overlap at the "Aggregate" node of Figure 3 (artwork).

No issues found with: page numbering (1-30 continuous, top right), L1 centered bold / L2 left bold heading consistency, captions above tables/figures with notes directly below (Tables 1-5, Figures 1-4), table rules/header rules, figures within margins, equation numbers (1)-(4) at right margin, Greek letters, minus signs, special characters (no boxes or '?').

Pages inspected: 30 (all of 1-30)
