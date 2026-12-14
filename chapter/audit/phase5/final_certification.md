# PHASE 5 TECHNICAL FINALIZATION COMPLETE — AUTHOR ACTION REQUIRED

The scientific and editorial work is complete for the files identified in [state.json](state.json). All 30 conditions evaluated. **28 PASS, 2 BLOCKED, 0 FAIL, 0 NOT APPLICABLE.** The two open conditions concern submission clearance. No submission, author attestation or external editing is certified.

| Gate | Status | Evidence and scope |
|---|---|---|
| G01 Repository | PASS | [Clean baseline](baseline.md). Reviewed diff, file list and new files. Only delivery materials, chapter sources and Phase 5 records changed. No commit or push. |
| G02 Implementation | PASS | Source inventory unchanged. Only the chapter renderer changed two diagram labels. |
| G03 Experiments | PASS | Identical before/after SHA-256 inventories of 35,817 files in src, configs, outputs and results. Release and primary artifact checks in [scientific review](scientific_integrity.md). |
| G04 No reruns | PASS | Read-only evidence checks, arithmetic and document production only. No training or experimental workflow. |
| G05 Science | PASS | Corrected learner labels, matched comparisons, support and aligned FPR. No remaining material contradiction identified. |
| G06 Mathematics | PASS | Four equations, paired identities, denominators, calibration, repair and harm reconciled with implementation and archived vectors. |
| G07 Numbers | PASS | [318 trace entries](numerical_traceability.csv) including supporting checks. Reconciled 1,365 aggregate contrasts and 1,469 levels against individual records. Archived interval endpoints checked without rerunning experiments. |
| G08 Statistics | PASS | Sign, signed-rank and paired t checks, BCa limits, Holm family, practical margins and conditioning distinguished. |
| G09 Classification | PASS | Primary contrasts separated from sensitivity checks, post hoc diagnostics and retrospective analysis. |
| G10 Reviewer | PASS | [R01–R22 and supplementary recommendations](reviewer_response.md) individually reconciled. |
| G11 Major concerns | PASS | Exposure specificity, chronology and competing losses addressed with bounded conclusions. |
| G12 Historical audits | PASS | CTK-01 through CTK-11 reconciled. [Revision log](revision_log.md) supersedes historical learner ambiguity. Earlier counts, attribution, calibration, masking, dose and reference-rendering issues revisited. |
| G13 Originality | PASS | Table 1 and framework identify the additional comparison against budget-matched joint absence and acknowledge prior withholding designs. |
| G14 Practice | PASS | Discussion connects detection gains to local retention, realized alerts and support. No deployment guarantee. |
| G15 Balance | PASS | Preserved uncertain residual pooling, negative effects, recovery versus new capability and chronology sign changes. |
| G16 English | PASS | Internal copy edit, terminology and concise section review complete. External editing belongs to G28. |
| G17 Voice | PASS | Third-person scholarly narrative. No inappropriate first-person authorial usage found. |
| G18 Length | PASS | [Word counts](word_count.md) 10,779 identified and 10,760 anonymous. |
| G19 Abstract | PASS | 126 words, third person. |
| G20 References | PASS | [31 verified works](references_audit.md), all cited. APA author–date output checked, volume/page defect corrected. No public or local book-specific cap found. |
| G21 Figures | PASS | Nine numbered, captioned, grayscale-checked vector sources and matching 600 dpi TIFFs. |
| G22 Tables | PASS | Eight called out, editable tables. All 258 cells matched. |
| G23 Definitions | PASS | Eleven definitions retained after references, including corrected dose and nominal FPR. |
| G24 TeX | PASS | Active 26-page PDF built with latexmk and Biber. No unresolved references or material warnings. |
| G25 Word | BLOCKED | Both DOCX files open, repaginate and pass structural checks. All math editable. Strict MathType compliance remains unverified. The registered executable is missing and the local folder contains fonts only. Obtain acceptance of native Word math or convert with licensed software and revalidate. |
| G26 Parity | PASS | [Cross-format comparison](manuscript_parity.md) found no unexplained substantive differences. |
| G27 Visual | PASS | All 122 rendered pages across the three layouts checked. No material defect found. |
| G28 Publisher | BLOCKED | [Publisher checklist](publisher_compliance.md) records conflicting rules, 17 exhibits versus advisory 15, author approvals, declarations, rights, independent editorial handling, professional copy editing and portal requirements. |
| G29 Regression | PASS | Rechecked full chapter, evidence, source claims, exhibits and reviewer matrix after trimming. No essential scientific result, contribution or qualification lost. |
| G30 Idempotence | PASS | Fresh isolated regeneration reproduced both DOCX files byte for byte. The verifier compares files without updating deliverables. |

## Release and recheck

Keep the identified master separate from double-anonymized review. The review copy withholds direct identifiers but a public study can be searchable. Do not submit internal audits or local source PDFs. Resolve G25 and G28 with the authors and editor before claiming full readiness. If copy editing, declarations or equation conversion change content, synchronize from the canonical source, recheck affected evidence, recount, render and review both documents, then refresh fingerprints. For an unchanged package, read state.json and run the [read-only check](verify.py) first. Do not regenerate satisfactory files in place.
