# Visual audit pass 5 part B (pages 31-59) - Word-rendered PDF, pass7 images

Date: 2026-12-12. Pages inspected: 29 (31-59), each image opened individually.

## Per-page table (in progress)

| Page | Status | Finding | Severity |
|---|---|---|---|
| 31 | OK | Prose, heading "Attribution, Replacement, and Calibration" starts mid-page with text below it; no issues; page number 31 top right | - |
| 32 | OK | Prose; bottom gap ~20% before kept-together Figure 5 (known) | known |
| 33 | OK | Figure 5 with caption above (bold "Figure 5." + italic title), Note directly below, same page; legend and axis legible, within margins; prose follows | - |
| 34 | OK | Heading + prose; Table 6 caption above, rules present (top, header, bottom), note below, numerics do not wrap; header spanners "Recall (%)" over Fed./Own/Worst and "Test FPR (%)" over Mean/Worst as source (known) | - |
| 35 | OK | Prose only; bottom gap ~25% (before kept-together float, known) | known |
| 36 | OK | Figure 6 at top with caption above, note below, three panels legible, within margins; heading "Client and Family Heterogeneity" follows note with prose; fine | - |
| 37 | OK | Prose; Spearman rho italic Greek renders correctly; bottom gap ~20% before Figure 7 (known) | known |
| 38 | OK | Figure 7 two panels, caption/note correct; heading "Exact Peer Exposure Dose" + paragraph; bottom gap ~25% before Figure 8 (known) | known |
| 39 | OK | Figure 8 two panels, legend, caption above and note below; prose continues; no clipping | - |
| 40 | OK | Prose, heading "Sensitivity to Feature Representation"; bottom gap ~10%, text references Table 7 | - |
| 41 | OK | Table 7 caption above, header spanners (Federation-wide / Own-domain) with rules, indented "95% interval" rows, numerics on one line, note directly below; no overflow; heading "Chronological Evaluation" followed by 2 lines of text (not stranded) | - |
| 42 | OK | Table 8 two-block layout (CTK/Pooling/Total; then Nonhidden/Mean FPR/Peer-present FPR) with rules, no wrapping of numbers, note below; bottom gap ~15% before Figure 9 (known) | known |
| 43 | OK | Figure 9 (timeline boxes + forest plot), caption above, note below, within margins and legible; prose follows | - |
| 44 | OK | Heading "Robustness Across Study Conditions" with text; no issues; RQ summary paragraph begins | - |
| 45 | OK | Level-1 centered bold heading "Discussion and Practical Implications" mid-page followed by text; level-2 "Interpreting Evidence of Family-Specific Benefit" followed by text; heading hierarchy consistent | - |
| 46 | OK | Prose only; bottom gap ~12% (heading "Choosing Operating Outcomes for Clients" moved to next page with keep-with-next; acceptable) | low/known |
| 47 | OK | Heading at top followed by text; prose clean | - |
| 48 | OK | Level-2 "Using the Framework Under Drift", level-1 centered "Threats to Validity" followed by 2 lines of text (not stranded) | - |
| 49 | OK | Level-2 heading "Construct and Internal Validity" with text; citations (Sebastián & Caballero, 2020; Arp et al., 2022) render; accented character fine | - |
| 50 | OK | Headings "Statistical and Temporal Validity", "External and Operational Validity" each followed by >=2 lines; italic t renders | - |
| 51 | OK | Level-1 centered "Future Research Directions" followed by text; page ends cleanly with ~8% gap | - |
| 52 | OK | Level-1 centered "Conclusion" with text; Conclusion continues to next page | - |
| 53 | OK | Conclusion ends cleanly mid-page with a full closing sentence (no residual AI-disclosure text); level-1 centered bold "References" heading follows with ~3 body lines of spacing, first entry (Allix) directly under it, not stranded; hanging indent (0.5 in) correct; DOI links on own lines; page ends after Augello 2025 with ~15% white gap before next 3-line entry (known/acceptable) | known |
| 54 | OK | References: hanging indent consistent, italics for journal/proceedings, ITASEC URL fits within margin; Darwish preprint title italic + [Preprint] correct; Haque entry splits across pages 54/55 (normal) | - |
| 55 | OK | Continuation of Haque entry (long iclr.cc URL wraps at margin, known); hanging indent preserved; entries alphabetical (Haque, Hemerik, Ishfaq, Jiang, Kamol, Khreasat, Lee, Li); Li entry splits across page boundary (normal) | known (URL) |
| 56 | OK | Li (2020) entry continues from p55 with URL wrapping inside margin (known); entries Li X., Liu, Mariconti, McMahan, Ongun with correct hanging indent and italics; ~12% bottom gap before a 3-line entry | known |
| 57 | OK | References Patel x2, Pendlebury, Popoola, Sabbah, Sebastian, Shao begins; consistent hanging indent; Shao entry splits to p58 (normal; both lines on p58 carry hanging indent) | - |
| 58 | OK | Shao entry completes, Zhang (final reference, matches LaTeX order: Shao then Zhang) ; centered bold "Key Terms and Definitions" follows directly (not on a new page; acceptable); 6 terms with bold term + definition, flush-left; bottom gap ~20% before 3-line next entry (known) | low (heading shares page with end of References) |
| 59 | OK | Last page: five remaining Key Terms, clean end, no stray content, no blank trailing page; page number 59 correct; remaining ~45% white space is natural end-of-document | - |

## Page-number continuity
Numbers 31-59 appear top right on every page, consecutive, same font, no skips or duplicates. No blank pages.

## Content integrity checks
- No raw LaTeX, placeholder text, "??" references, or broken characters on any of the 29 pages (minus signs, Greek rho, en dashes, accented names Sebastian/Galvez/Hubner/Aguera render correctly).
- Figures 5-9 and Tables 6-8 all present, each with caption directly above and note directly below on the same page; no figure/table crosses a page boundary; nothing exceeds margins.
- "AI Assistance Disclosure" section absent in the Word render (also absent in LaTeX main.pdf); Conclusion ends cleanly on p53, References heading begins correctly on same page with first entry beneath it.
- Reference list order and last entry (Zhang) match LaTeX.

## Ranked distinct issues
1. (low) Key Terms heading starts immediately after the last reference on p58 rather than on a new page; stylistic, consistent with book-chapter flow, not defect.
2. (low) Key Terms heading/term capitalisation "Federation-Wide Unseen Recall" vs running text "federation-wide"; and its definition restates the term. Cosmetic.
3. (low) Figure 6/8 axis labels use "Central" while text and tables use "Centralized"; label inconsistency inside figure art only.
4. (low/known) Bottom white gaps 12-28% on pp 32, 35, 37, 38, 42, 46, 53, 56, 58 before kept-together floats or multi-line reference entries.
5. (known) Long URLs on pp 54-56 wrapping at right margin; Table 6 header spanner as in source; Key Terms in source order.

## Verdict
SHIP-BLOCKING defects: none
