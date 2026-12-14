# Reconciled baseline

Branch paper tracked origin/paper at 8087480a627121de76e667ef569a19a23113b9bf (Finalize). No staged, unstaged or untracked changes were reported before editing. The Word migration in f582fa1 followed the manuscript work in 3eb11f9 and 33fff56. The earlier disclosure removal was intentional. The new statement is limited to the work actually performed in Phase 5.

The active source is chapter/latex/main.tex, with preamble.tex, twelve section files, references.bib, nine vector figures and the manuscript-only figure renderer. The parallel CTK-Android_Chapter.tex/PDF, older raster assets, migration backups, humanization records and earlier audits are historical. Current and previous publisher resources are distinguished in [compliance](publisher_compliance.md). The proposal and existing instructions revealed no private acceptance letter or narrower reference limit. The scientific inventory includes configs, src, results, outputs, data documentation and release manifests. See [scientific integrity](scientific_integrity.md).

| Baseline item | Verified value |
|---|---|
| DOCX SHA-256 | 311305932cf659e8fcd4c45a33e3683bd7fcec4a59edaca733d07aa2e4116992 |
| Active PDF SHA-256 | 134ba18a61cc7c7d7d2eabce521c827f84972a707b13bbcd405b715b7c1cdcb5 |
| Word render | 60 pages, 15,774 words, 125 abstract words, 13 Office Math objects, zero revisions/comments |
| Active TeX PDF | 33 pages, readable. Isolated biblatex-apa compilation and original Word build succeeded. |
| Organization | Abstract, ten main sections, references and 11 definitions. No initial keywords. Four RQs and five contributions. |
| Exhibits | Nine figures, eight editable tables, four numbered formulas, 50 citation commands and 31 distinct works |

The isolated migration pipeline parsed all sections, rendered citations and compared the complete generated package to the supplied DOCX. SHA-256 matched byte for byte, including all paragraphs, author block, tables, artwork, captions, references and definitions. No newer Word-only scientific text required a merge. Formatting differences included Word's named section reference, inline captions, native math, paragraph layout and deferred figures. The submission TIFF set already used 600 dpi. Historical readiness counts (31 PDF pages, 26 references) predate this baseline. The supplied estimate of ten terms missed one definition.

Outstanding scientific issues included a centralized label in a learner-independent diagram, two family references with the wrong implied learner, an unsupported aligned FPR range, an unqualified pairing statement, omitted masking and repair rules and a per-peer dose ambiguity. See [revision rationale](revision_log.md) and [native counts](word_count.md).
