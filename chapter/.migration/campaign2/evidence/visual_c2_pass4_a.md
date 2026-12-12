# Visual audit c2 pass 4 (A): pages 1-20

- DOCX sha256 (per brief): 71a4d9e8eb4a51f5d662f07328339875d1f363e886f4ec50672604b796b01e23 (verified = campaign2/staging/c2g.docx; note chapter/CTK-Android_Chapter.docx currently has a different hash f0f3e254..., not the audited file)
- Renderer: Microsoft Word 16, 110 dpi, US Letter PNGs render/c2g/w-01..w-20.png
- Pages inspected: 1-20, each individually; Tables 1-2-3 and Equations (1)-(4) additionally inspected at 2x crops.
- Page numbers (top right) match PDF page 1-20 on every page.

## Per-page

| Page | Content | Defects |
|---|---|---|
| 1 | Title, authors, affiliations, Abstract, start of Introduction | none |
| 2 | Introduction body | none |
| 3 | Intro body, "Research Questions" heading, RQ1 | none |
| 4 | RQ2-RQ4, "Contributions and Chapter Organization", list items 1-2 | bottom gap ~75 px (item 3 moves to p5); acceptable |
| 5 | List items 3-5, closing para, "Background and Related Work", first para | none |
| 6 | Related work, "Android Representations, Labels, and Evaluation" | none |
| 7 | Body | none |
| 8 | Body, "Federated Learning Under Uneven Threat Coverage" | none |
| 9 | Body | none |
| 10 | Body, ends ~120 px above bottom margin | gap before next heading (heading moved to p11); acceptable |
| 11 | "Comparing Exposure Designs", 3 paras | bottom gap ~75 px because Table 1 block moves to p12; acceptable |
| 12 | Table 1 + note + body | Table 1 header cell "CELEST (Ongun et al., / 2025)" wraps leaving "2025)" alone; several body cells end in a single orphan word ("recall.", "unreported." x3, "omission.", "checks."); col-1 labels "absence"/"controls" wrap alone |
| 13 | Body, framework heading, targets heading, math inline | ~120 px bottom gap (Table 2 pushed to p14); acceptable |
| 14 | Table 2, body, "Recall Contrasts", Eq (1) | Table 2 col 2 cells wrap a lone word ("client", "pools") though column has room; "instance x" uses upright x while other math variables are italic; Table 2 bottom rule is tight to following paragraph (no note, acceptable); Eq (1) fraction/bars render correctly |
| 15 | Eqs (2)-(4), body | Eqs (2),(3),(4) are individually centered so "=" signs do not align (cosmetic); small space before period in Eq (4) |
| 16 | Figure 1 caption, figure, note, heading, body | none (caption/figure/note stay together) |
| 17 | Body, Table 3, "Identity Groups..." heading | Table 3 is narrower than text block and indented (x=170-765) while Tables 1-2 span full width and the caption is flush left (inconsistent table width/alignment); gap between Table 3 bottom rule and next heading is tight (~35 px) |
| 18 | Figure 2 caption, figure, note, body | none |
| 19 | Body (no tables/figures); "frmy" is genuine | none |
| 20 | "Training Samples and Design Extensions", body | none |

## DEFECTS

### Ship-blocking
None.

### Minor
1. p12 Table 1 header cell column 2: "2025)" wrapped alone onto second line; other cells with a single-word last line (recall., unreported. x3, omission., checks.). Fix by widening col 2/3 or non-breaking spaces ("et al., 2025)").
2. p14 Table 2: lone-word wraps "client" (row Absent everywhere) and "pools" (row Full exposure) in the "Eligible fit rows" column; column could be a little wider (rebalance with col 1, which has unused width).
3. p17 Table 3 width/alignment differs from Tables 1-2 (narrow, indented relative to caption and text margin).
4. p14 inline math: "for instance x" has upright x; elsewhere variables (z, c, s, a) are italic.

### Cosmetic
5. p15 Eqs (2)-(4) not aligned on the equals sign (each centered separately); optionally align.
6. p15 Eq (4): thin extra space before the closing period.
7. Figure 1 first cited on p14 but appears on p16 (two pages later); layout acceptable, noted only.
8. Table 3 has no "Note." line (consistent only if intentional; Tables 2 and 3 have none, Table 1 has one).
