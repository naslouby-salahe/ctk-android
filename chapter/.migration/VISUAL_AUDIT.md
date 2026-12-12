# VISUAL AUDIT
Renderer: Microsoft Word 16.0 (build 16.0.20625) on the Windows host, DOCX → PDF → 100-dpi PNG per page (LibreOffice Writer is not installed). Every page opened individually by independent subagents (fresh context each time); no montages.
| Audit | Candidate | Pages inspected | Reports | Outcome |
|---|---|---|---|---|
| 1 | pass1 (initial layout) | 30 + 29 = 59 | evidence/visual_pass1_a.md, _b.md | defects found (below) |
| 2 | pass3 (after corrections) | 30 + 29 = 59 | evidence/visual_pass2_a.md, _b.md | 2 of the audit-1 defects still open (Table 5/7 wrap; Figure 1 gap) → fixed |
| 3 | pass5 | 30 + 29 = 59 | evidence/visual_pass3_a.md, _b.md | no ship-blocking defects |
| 4 | pass6 | 30 + 29 = 59 | evidence/visual_pass4_a.md, _b.md | no ship-blocking defects (superseded: later change below) |
| 5 (final, after last modification: AI-disclosure section removed on author instruction) | pass7 = delivered file, sha256 `65b747a45774da45fbf947001d7c7883cceb0417cd4935f915e604c04eae17ef` | 30 + 29 = 59 | evidence/visual_pass5_a.md, _b.md | **no ship-blocking defects** |
The delivered file's Word render (rendered/final/delivered_word.pdf) has text identical to the audited pass7 render.

## Defects found and resolved (each fix targeted a recorded defect)
1. HIGH p28 raw `\texttt{36807f0}`/`\texttt{9bf24e3}` leaked → parser fixed (href text parsed recursively).
2. MEDIUM Table 5 / Table 7 interval columns too narrow, brackets wrapped → column-width heuristic rewritten (math text counted at full width); verified single-line on pages 29 and 41.
3. MEDIUM large white gaps before kept-together tables/figures (up to 45% of a page) → float placement tuned against Word renders (floats deferred past following paragraphs/headings, never stranding a heading); remaining gaps 10–28%.
4. LOW inline statistics (p, ρ, α, μ, subscripted variables) in a different math font → simple expressions typed as italic Times New Roman text (IGI math guide allows); complex expressions remain native OMML.
5. Table 5 note detached from its table (p29/30) → resolved by re-pagination.
6. Equation (4) tight spacing → spacing 8/10 pt.
7. Audit-3 compliance finding (formatting): full stop after inline equation moved inside the equation object (page 13 only; pixel diff vs pass5 limited to page 13).

## Accepted, non-blocking (all LOW; reported)
- Cambria Math in native Word equation objects (inherent to Word equations).
- Bottom white gaps of 10–28% before kept-together floats (pp 4, 11, 13, 23, 32, 35, 37, 38, 54, 55) and the References / Key Terms headings starting mid-page.
- Figure 3 arrowhead overlap and Figure 8 tick crowding are inside the original artwork (unchanged from the source figures).
- Key Terms in source order (not alphabetical): content, not rendering.
- "instance x" upright and "frmy": both exactly as in the LaTeX source.
- Table 6 header: "Recall (%)" spans four columns exactly as in the source; the LaTeX (lr) trimming gap between the two spanner rules is not reproduced, so the rules read as one continuous line (two auditors misread this as a 3+3 split; checked at 220 dpi and in the XML: spans 4+2).
- Table 2 column gutter is tight (≈0.08 in) but legible.

8. Author instruction (2026-12-12): AI Assistance Disclosure section removed from the manuscript; only pages 53–59 re-flowed (pixel diff pass6→pass7); full audit 5 repeated on all 59 pages.
