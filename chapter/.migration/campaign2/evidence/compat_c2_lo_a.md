# Compatibility audit C2, LibreOffice 24.2 render, pages 1-31

DOCX sha256 71a4d9e8eb4a51f5d662f07328339875d1f363e886f4ec50672604b796b01e23
Source: render/c2g/l-01.png .. l-31.png, each page viewed individually (110 dpi).

## Verdict
No real defects found in pages 1-31. Equation (1) is clean. Renderer differences only.

## Per-page notes
- p1: Title block, affiliations with superscripts, Abstract, Introduction start. Clean.
- p2-p3: Body text, italic terms (complementary threat knowledge, pooling). Clean.
- p4: RQ2-RQ4 indented paragraphs, numbered list 1-2. Clean.
- p5: List items 3-5, "Background and Related Work" heading. Clean.
- p6-p10: Body text, diacritics (Gálvez, Sebastián, González) correct, curly quotes and en dashes OK. Clean.
- p11: Heading, text referencing Table 1. Clean; lower-page whitespace is because Table 1 moved to p12.
- p12: Table 1 (4 columns, 6 rows) complete, wrapped text inside cells only, no clipping; top/mid/bottom rules present; Note present. Clean.
- p13: Inline math (C, H_{s,c}, c in C) renders correctly, no red marks. Clean.
- p14: Table 2 complete with caption. Inline math T^g_{s,c}, H_{s,c}, z_{a,s,c}(x), tau_{a,s,c}(alpha) renders OK (script letters italic: renderer-difference). In LO, Equation (1) falls on p15 not p14 (pagination difference).
- p15: Equation (1) renders cleanly: summation with x in T^g_{s,c} under it, indicator 1{z>tau}, denominator |T^g_{s,c}| with BOTH vertical bars present, trailing period, number (1) right-aligned. No red or error marks. Equations (2)-(4) clean with Delta superscripts (CTK, pool, total) and subscripts; numbers (2)-(4) right-aligned. Inline R^g_{a,s}(alpha), r^g_{a,s,c}(alpha), L_s, A_{m,s}, P_{m,s}, F_s render OK.
  Renderer-difference: operator spacing in math is slightly wide and superscript text "CTK"/"pool"/"total" is letter-spaced (LO math italic); Word will differ.
- p16: Figure 1 complete, within margins, caption (bold "Figure 1." plus italic title) and Note present; triangle/circle/square/cross symbols render. Clean.
- p17: Table 3 complete, numeric columns right-aligned, total row rule present. Clean.
- p18: Figure 2 flow diagram complete, caption and Note present. Clean.
- p19: Clean. Content query only (not a render defect): "All 1,921 rows for frmy fit a single identity component" - "frmy" appears to be a family label; confirm it is intended (not a corrupted word).
- p20-p22: Body text. Clean. p22 has bottom whitespace because the next heading plus Table 4 moved to p23 (renderer-difference, keep-with-next).
- p23: Table 4 complete (3 columns), mu symbol italic OK. Clean.
- p24: Figure 3 complete, caption and Note present. Clean.
- p25: alpha, "1 - alpha" inline math OK. Clean.
- p26-p28: Body text; inline monospace hashes (36807f0, 9bf24e3) render in monospace font. Clean.
- p29: Text then about 40% blank at bottom because Table 5 caption+table moved to p30 as a block. Renderer-difference (pagination), not a defect. p_Holm subscript renders OK.
- p30: Table 5 complete (4 columns, interval rows indented), minus signs present (U+2212), Note present. Bottom ~35% blank because Figure 4 moved to p31. Renderer-difference.
- p31: Figure 4 two-panel chart complete, caption and Note present. Clean.

## Classification
Renderer-differences (not defects):
- Script/italic math letters, math operator spacing, pagination shifted by one page (Eq 1 on p15 instead of p14).
- Whitespace at bottoms of p11, p22, p29, p30 caused by keep-together of caption+table/figure blocks.

## DEFECTS
None in pages 1-31.
(Query for author, content-level: "frmy" on p19.)
