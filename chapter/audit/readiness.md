# CTK-Android working manuscript verification

The refined [LaTeX chapter](../latex/main.tex) and [compiled PDF](../latex/main.pdf) are ready for author-led stylistic and editorial review. The working PDF includes author names, restored affiliations, and an AI-assistance disclosure. Submission requires the authors to verify the disclosures and the publisher's AI-assistance policy, prepare the anonymized review copy, and transfer the chapter to Word. [Official chapter call](https://www.igi-global.com/publish/call-for-papers/call-details/10325) · [Contributor guidelines](https://www.igi-global.com/publish/contributor-resources/before-you-write/).

## Manuscript and format

| Item | Verified result |
| --- | --- |
| Source | The active source is `chapter/latex/main.tex`, with twelve section files and the APA 7 bibliography. |
| Counts | **31 pages, 9 figures, 8 editable tables, 4 numbered equations, 26 cited references, and 11 key term definitions.** |
| Word count | **13,507** across the counted chapter components, or **12,104** excluding headings, captions, tables and notes. Both exceed the call's 10,000-word minimum. |
| Word-count breakdown | Main prose **10,885**, abstract **130**, table text/captions/notes **1,249**, references **797**, key terms **292**, and section headings **154**. |
| Counting method | TeXcount 3.1.1 on the section sources, with float bodies temporarily isolated and counted separately. Reference words come from the rendered APA bibliography with wrapped words and URLs recombined. Front matter, the short disclosure, equation tokens and text embedded in figures are excluded. |
| Title and abstract | The title and subtitle contain 69 and 27 characters. The third-person abstract satisfies the 100–150-word requirement. |
| References | All 26 cited entries resolve. The inventory's 28 PDFs match their SHA-256 digests and page counts. Four cited editions have access exceptions, documented in the [inventory](../references_pdf/reference-inventory.csv) and [literature audit](literature-verification.md). |
| Figures | Nine vector originals and matching single-page, LZW-compressed TIFFs. Each TIFF is 2,970 pixels wide at 450 DPI, providing at least 450 DPI at the manuscript's maximum 6.6-inch figure width. The symbols and line styles were inspected in grayscale. [Publisher image guide](https://www.igi-global.com/publish/contributor-resources/image-guide/). |
| Build | LaTeXmk, pdfTeX and Biber. The final logs report no compilation errors, undefined citations or cross-references, missing characters, or overfull or underfull boxes. |

## Scientific and visual review

| Review | Findings and revisions |
| --- | --- |
| First scientific pass | Compared the chapter with all ten pages of the original reviewer report and checked the closest exposure studies in their original manuscripts. Reframed originality around the paired three-arm Android recall decomposition. Distinguished CELEST's reciprocal local withholding from CyberForce's all-agent omission condition. Strengthened the matched-replacement, negative-control, client heterogeneity, and negative-transfer interpretations. |
| Second scientific pass | Tested the revised interpretation against the released data, including seed-level decomposition arithmetic, natural-scarcity target exposure, the worst-client estimands, and empirical equal-FPR diagnostics. Checked all twelve cells in Table 7, including the previously omitted nine-seed own-domain priority group. Verified chronological effects and realized FPRs under all four protocols. Corrected the prose to describe an average own-domain recall loss, which is a different estimand from a raw count of missed apps. |
| Visual audit | Inspected all 31 rendered pages and all nine figures in grayscale. Rebuilt the exposure, cohort and training diagrams, labeled the dose origin and moved the temporal figure alongside its interpretation. Fixed the clipped headroom label in Figure 1. A final raster comparison identified two changed pages, which were re-inspected. The remaining 29 page rasters were identical to the reviewed version. |

The [reviewer-response matrix](reviewer-response.md) covers the 22 numbered remarks, three major concerns, and off-table recommendations. Source selectors and provenance appear in [Methods and reproducibility](methods-and-reproducibility.md) and [Results evidence](results-evidence.md). The supported recall contrasts remain specific to the modeled intervention and the reconstructed corpus. Matched replacement and the calibration diagnostics leave the separate contributions of representation, optimization, and thresholds unidentified. The retrospective chronological analysis leaves external prospective transport untested. The test-derived equal-FPR analysis is a retrospective comparison of scores.

## Git and evidence boundaries

The starting worktree was clean on `paper` at **520f737b53956eae6da02fc3503d5965792cb23e**. Local and remote-tracking `main` point to **36807f022c98d82137e18537a38ee8ae7908c64b**. The evidence release records execution and analysis revision **9bf24e3d5e061e98cd6c961a836eb081fbbefd81**. All 282 release manifest digest entries matched the existing evidence. The original DOCX SHA-256 remains `aad7817e835d10c98d5ea63585f2c787ac2caf26c1c368e3447f10d426994f96`. The diff is confined to the active chapter, figure assets, and existing audit notes. The original Word manuscript, historical LaTeX document, proposal, data, configurations, research code, and reported evidence were left untouched.

For an isolated local rebuild, run from `chapter/latex` with TeX Live, latexmk, Biber, and biblatex-apa installed:

```sh
build_dir=$(mktemp -d)
latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir="$build_dir" main.tex
```

The chapter figures can be regenerated with `figures/rebuild_figures.py` in an environment with Matplotlib and Pillow. It reads finalized result CSVs and writes the chapter's corresponding vector and TIFF assets.
