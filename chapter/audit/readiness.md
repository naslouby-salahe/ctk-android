# CTK-Android working manuscript verification

The reconstructed [LaTeX chapter](../latex/main.tex) and its [31-page PDF](../latex/main.pdf) are ready for author review. The working PDF carries the existing author names. The eventual submission and its publication-policy compliance remain separate decisions for the authors. The current [contributor guidelines](https://www.igi-global.com/publish/contributor-resources/before-you-write/) exclude fully AI-generated manuscripts. This working draft is an internal review artifact. The publisher requires an eventual Microsoft Word submission and uses double-anonymized review. [Official chapter call](https://www.igi-global.com/publish/call-for-papers/call-details/10325).

## Manuscript and format

| Item | Verified result |
| --- | --- |
| Main source | main.tex, preamble.tex, twelve section files and one APA 7 bibliography. The historical LaTeX, PDF and DOCX remain available at their original paths. |
| Word count | **11,874** across abstract, prose, references and key terms, against the call's 10,000-word minimum and the working target of 11,000–12,000. |
| Words by component | Abstract **134**, main body **10,670**, rendered references **798**, Key Terms and Definitions **272**. |
| Counting method | TeXcount 3.1.1 text counts for individual section files. The rendered bibliography was extracted by Poppler and counted by tokens, excluding heading and page numbers and rejoining words split at line wraps. The total excludes front matter, section headings, exhibit captions and equation tokens. Supplementary notes, display elements and headings do not determine minimum-length compliance. |
| Title and abstract | Preferred title and subtitle contain 69 and 27 characters. The third-person abstract meets the 100–150-word requirement. |
| Chapter apparatus | 9 numbered figures with callouts, 8 editable tables, 4 numbered equations, 10 key terms and 26 cited bibliography entries. |
| References | Each of the 26 bibliography keys is cited and resolves in the APA 7 PDF. The [literature verification](literature-verification.md) and [reference inventory](../references_pdf/reference-inventory.csv) document source versions and access. The reference library contains 28 verified local PDFs, including seven additions. It records four access exceptions. |
| Figure exports | Nine new vector PDFs and nine separate compressed TIFFs at 450 DPI and 2,970 pixels wide. Caption notes identify scope, operating point, units and uncertainty where applicable. The figures were checked in grayscale and at their manuscript dimensions. [Publisher image guide](https://www.igi-global.com/publish/contributor-resources/image-guide/). |
| Compile | LaTeXmk, pdfTeX and Biber. The final logs contain no undefined citations, undefined cross-references, missing characters, warnings, or overfull/underfull boxes. Intermediates were kept outside the worktree. |

## Scientific and visual review

The [reviewer-response matrix](reviewer-response.md) records the actions for all 22 numbered items, the three critical concerns and the report's other applicable suggestions. [Methods and reproducibility](methods-and-reproducibility.md) and [Results evidence](results-evidence.md) supply artifact selectors and analysis scope.

| Review | Material finding and correction |
| --- | --- |
| First scientific review | Clarified the primary abstract comparator, own-domain denominator, natural-scarcity target exposure, focal-minus-joint absence comparison, the 2-point trade-off and operating gates, temporal eligibility screening and full-exposure reference. Revised the limits on label, mechanism and privacy claims. |
| Independent second scientific review | Verified the scientific corrections across the revised methods, results and abstract. Rechecked the numerical cells and interval endpoints of all four Results tables and the four client cohort rows against the release. Rechecked APA output, citation coverage, exhibit callouts and layout. |
| First full-page audit | Rendered the original 32-page working draft at 126 DPI. The old training-loop annotation intersected its arrow. The revised diagram separates them. Adjusted opening typography, figure notes, numeric labels, and reference spacing. |
| Second full-page audit | Rendered and inspected all 31 pages of the revised draft at 140 DPI. Inspected figures separately in grayscale and rechecked captions, equations, reference list and page numbers. The final small corrections required recompilation. Image comparison identified five changed pages, which were re-rendered and visually checked. The other 26 page rasters were identical. |

The primary FedAvg decomposition remains conditional on the controlled corpus and fit intervention. Neither matched replacement nor post-hoc calibration adjustment establishes a single causal learning mechanism. Restricted temporal support, protocol variation and lack of external validation bound transportability. The known-malware recall loss persists and changes the performance evaluation. Privacy, communication and adversarial resilience require separate measurement.

## Git and evidence boundaries

Initial local and remote heads were paper **0551505e018d4efd5a09fe3fbecf1b6b49fa84a6** and main **36807f022c98d82137e18537a38ee8ae7908c64b**. Both heads were rechecked after reconstruction. The published evidence records execution and analysis revision **9bf24e3d5e061e98cd6c961a836eb081fbbefd81**. All 282 committed evidence-file digest entries were independently recomputed. The worktree's original source, historical PDF and original DOCX hashes match intake. Only chapter manuscript, editorial material, figure assets and the reference library were added or revised. Training, data processing and evidence generation were never run during the reconstruction.

For an isolated local rebuild, run from chapter/latex with TeX Live, latexmk, Biber and biblatex-apa installed:

```sh
build_dir=$(mktemp -d)
latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir="$build_dir" main.tex
```

The resulting main.pdf is produced from the active modular chapter. The chapter figures can be regenerated with figures/rebuild_figures.py in an environment with Matplotlib and Pillow. The script reads finalized result CSVs and writes only chapter figure PDFs and TIFFs.
