# Visual audit pass 3 (part A) - pages 1-30

Date: 2026-12-12
Source: /home/naslouby/Projects/ctk-android/chapter/.migration/rendered/pass5/pg-01.png ... pg-30.png
Pages inspected: 30 (each opened individually)

## Per-page table

| Pg | Status | Finding | Severity |
|----|--------|---------|----------|
| 1 | OK | Title, authors, affiliations with superscripts, Abstract and Introduction headings (L1 centered bold) render cleanly; page number top right. | - |
| 2 | OK | Body text only; no defects. | - |
| 3 | OK | "Research Questions" L2 left bold; RQ1 block indented, italics correct. | - |
| 4 | OK | RQ2-RQ4, L2 heading, numbered list 1-2; ~9% bottom gap (normal). | - |
| 5 | OK | List items 3-5, L1 "Background and Related Work" centered bold. | - |
| 6 | OK | L2 heading "Android Representations, Labels, and Evaluation"; text fine. | - |
| 7 | OK | Body text only. | - |
| 8 | OK | L2 heading "Federated Learning Under Uneven Threat Coverage"; text fine. | - |
| 9 | OK | Body text, curly quotes correct. | - |
| 10 | OK | Section ends; ~13% bottom gap (next L2 heading + paragraph begins p11); acceptable. | low |
| 11 | OK | L2 heading "Comparing Exposure Designs" at top; ~9% bottom gap before kept-together Table 1 (minor). | low (known) |
| 12 | OK | Table 1 caption above, 4 columns no overflow, note directly below on same page; rules present; text follows. | - |
| 13 | OK | L1 heading, inline math (script C, H_{s,c}) renders; ~18% bottom gap before kept-together Table 2 (known). Cambria Math inline (known). | low (known) |
| 14 | OK | Table 2 + note-free table, rules ok; eq (1) with right-margin number (1) renders correctly; 'instance x' non-italic matches LaTeX source. | - |
| 15 | OK | Eqs (2)-(4) aligned, numbers at right margin; "where R..." continuation matches LaTeX original (no missing equation). Cambria Math (known). | - |
| 16 | OK | Figure 1 caption above, figure fully within margins, text legible, note directly below on same page; L1 + L2 headings follow. | - |
| 17 | OK | Table 3 caption above, numeric columns right-aligned, no wrapped numeric cells, rules present (top, header, total, bottom), table centred narrower than text width (acceptable). | - |
| 18 | OK | Figure 2 caption above, figure within margins, legible, note below on same page. | - |
| 19 | OK | "frmy" is a family name (verified in LaTeX source, p11 of main.pdf) - not a typo; plain text rendering (LaTeX used same word). | - |
| 20 | OK | Body text only. | - |
| 21 | OK | L2 heading "Chronological Evaluation"; body text only. | - |
| 22 | OK | L1 "Learning and Evaluation Protocol" centered bold, L2 left bold; no stranded heading. | - |
| 23 | OK | Table 4 caption above, 3 cols, no overflow (right column "FedAvg schedule, strength 0.1" reaches right margin exactly, acceptable); ~22% bottom gap before kept-together Figure 3 (known type, marginally above the quoted 12-20%). Inline mu italic correct. | low (known gap) |
| 24 | OK | Figure 3 caption above, within margins, note below same page; arrowhead overlap inside artwork near Aggregate node (known). | low (known) |
| 25 | OK | L2 heading at top; inline "1 - alpha" math fine. | - |
| 26 | OK | L2 heading "Paired Inference and Evidence Status"; body text only. | - |
| 27 | OK | Bold run-in indented paragraphs (four evidence groups) consistent; no defects. | - |
| 28 | OK | L2 "Reproducibility"; commit hashes in monospace (intentional code style); URL plain text; L1 "Experimental Results" centered bold. | - |
| 29 | OK | L2 heading at top; Table 5 caption above, note below on same page, numeric cells (incl. bracketed CIs, true minus signs) on one line, rules intact; p-value subscript "Holm" fine. | - |
| 30 | OK | Figure 4 caption above, two-panel figure within margins, legible, note below on same page; page-number continuity 1-30 unbroken. | - |

## Ranked distinct issues

1. (low, known) Bottom white gaps before kept-together floats: p13 (~20%, before Table 2), p23 (~22%, before Figure 3); minor ones p11 (~9%), p10 (~13%). Not defects of content; consistent with kept-together floats.
2. (low, known) Cambria Math in native Word equations/inline math with sub/superscripts: pp 13-15 (inline script letters, eq (1)-(4)). Equations render correctly with right-margin numbers (1)-(4).
3. (low, known) Figure 3 (p24): arrowhead overlap at the Aggregate node inside the artwork.
4. (cosmetic, very low) p23 Table 4: text "FedAvg schedule, strength 0.1" ends flush at right margin (no overflow).
5. (info) p19 "frmy" is a family name verified in LaTeX source (not a typo); it is not typographically distinguished (LaTeX likewise).

No missing or duplicated content, no raw LaTeX/placeholder text, no boxes or missing glyphs, no stranded headings, no detached captions/notes, no blank pages, no figures beyond margins, no table overflow or wrapped numeric cells observed on pages 1-30. Heading styles consistent (L1 centered bold, L2 left bold). Page numbers 1-30 continuous, top right.

## Verdict

SHIP-BLOCKING defects: none
