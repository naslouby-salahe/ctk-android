# Response to the original ten-page review

The numbering below follows the detailed list on pages 7–8 of revue_manuscrit_CTK-Android.pdf. Locations refer to the final identified Word layout. Evidence labels are searchable in [the numerical inventory](numerical_traceability.csv), [the methods review](scientific_integrity.md) and [the literature review](references_audit.md). PASS means the requested issue was addressed at the level the available evidence permits.

| ID | Concern | Baseline and action | Final location and verification | Status |
|---|---|---|---|---|
| R01 | Abstract structure | Partial. Lead with the attribution gap, compare arms and end with a practical consequence. | p. 1, 126 words. Table 5 and nonhidden change in Fig 6 records. | PASS |
| R02 | Android context | Partial. Introduce uneven market and period coverage before federated learning, updates and heterogeneous objectives. | pp. 1–3. Drebin, MaMaDroid, TESSERACT, LAMDA, FedAvg and FedProx. | PASS |
| R03 | CTK versus precedents | Partial. Define incremental recall early and acknowledge peer withholding and all-agent omission. | pp. 3, 7–9. CELEST IV-B, CyberForce V-B. | PASS |
| R04 | Compare exposure designs | Already addressed. Retain all six dimensions including budgets, endpoints and controls. | Table 1, p. 8. Author-version locators verified. | PASS |
| R05 | Four research questions | Already explicit. Retain links to analyses and give direct answers. | pp. 3–4 and 36. Decomposition, subgroup response, retention and robustness. | PASS |
| R06 | Equation rendering and definitions | Partial. Repair the link between target and macro recall and remove ambiguous full-exposure wording. | p. 11, Eqs. 1–4. Checked native fractions, sums, delimiter, strict inequality, indices and signs against PDF p. 7. | PASS |
| R07 | Client selection and imbalance | Partial. Define June inclusively and relate the two market-heavy malware cohorts to the Play split. | pp. 12–13, Table 3. Dataset-client-audit, four prevalence ratios. | PASS |
| R08 | Partition selection | Partial. Explain earliest maximizing candidate, support conditioning and salts. | pp. 13–15, 35. CTK-03, First candidate, salt sensitivities. | PASS |
| R09 | Temporal evaluation | Superseded by completed retrospective study. Retain the negative permission result and different realized alert rates. | pp. 16–17 and 33–35, Table 8 and Fig 9. CTK-07. | PASS |
| R10 | Exclusions and refills | Existing symbols retained. Correct the full panel and distinguish single from simultaneous assignments. | p. 10, Table 2 and Fig 1, CTK-01 and CTK-03. | PASS |
| R11 | Family label uncertainty | Coverage already measured. State that accuracy cannot be inferred. | pp. 14, 40. Family support, supplied labels and AVClass2. | PASS |
| R12 | FedAvg and calibration diagram | Existing diagram correct. Correct prose that implied it showed training only. | pp. 17–19, Table 4 and Fig 3, CTK-10 and CTK-11. | PASS |
| R13 | Metric denominators | Partial. Distinguish pooling within targets, equal supported cells and pooled trials. | pp. 11, 19–20, 23. Equation 1 and evaluation code. | PASS |
| R14 | Small-seed inference | Partial. Specify pairing, bootstrap unit, Holm family and sensitivity procedures. | pp. 20–22, 35. CTK-08, Test sensitivity and Identity sensitivity. | PASS |
| R15 | Attribution | Partial. Include replacement composition, training and threshold pathways. | pp. 11–12, 24–25, 36. Fig 5, Calibration and focal-exclusion rows. | PASS |
| R16 | Negative transfer | Partial. Define masking, separate minima from anchored outcomes and compare blending. | pp. 26–27 and 37–38. Fig 6, Masking, Local worst client held fixed. | PASS |
| R17 | Family variation | Partial. Correct learner references and distinguish absence recall, other exclusions and exploratory centroid association. | pp. 28–30. Fig 7, family-level.csv, Expanded families. Mechanisms remain open. | PASS |
| R18 | Dose interpretation | Partial. Restore 50, explain total realized dose, uncertainty and heterogeneity. | pp. 30–31. Fig 8, exact-dose-effects and consistency records. | PASS |
| R19 | A/B/C/D evidence labels | Replace ambiguous letters with named classes and seed ranges. Primary testing family remains narrow. | pp. 20–21 and each results subsection. CTK-08, evidence inventory. | PASS |
| R20 | Reproduction | Partial. Confirm both public revisions and environment, list data, setup, planning, campaign and report procedures. | pp. 21–22. Reproduction rows and execution README. Review version withholds identifying links. | PASS |
| R21 | Privacy | Already bounded. Identify update and pooled preprocessing risks without a security guarantee. | pp. 18 and 40. CTK-10, shared fit transformations. | PASS |
| R22 | Conclusion and future work | Partial. Remove frequency claims about high FPR. Retain one decisive quantitative comparison. | pp. 40–41. External chronological validation, alert budgets, communication, privacy and robustness. | PASS |

## Major concerns

| Review | Resolution and evidence | Verification |
|---|---|---|
| A, pp. 8–9. Is this pure transfer? | pp. 24–25, 36, 39. Wrong-family exposure differs from relevant exposure by 10.04 pp. Matched replacements retain 8.61 pp. Focal exclusion changes the contrast. Equal test FPR is diagnostic only. No pathway-specific causal result follows. | PASS, CTK-02, Fig 5 and Calibration |
| B, p. 8. Does evaluation respect time? | pp. 16–17 and 33–35. The two-domain retrospective extension addresses the original omission. The sign changes by representation, membership and support differ, and upstream availability is unresolved. No prospective claim. | PASS, CTK-07, Table 8 |
| C, pp. 8–9. Does collaboration sacrifice other detection? | pp. 26–30, 37–38. FedAvg loses 3.61 pp on nonhidden and 3.39 pp on overall own-domain recall. Equal Blend gains 1.70 pp on nonhidden malware. Cell repair is a separate outcome. | PASS, CTK-05/06, Table 6 and Fig 6 |

## Other recommendations

* Pages 1–2 and 9–10. Introduction names federated learning, explains the gap, then gives four questions, five contributions and an unnumbered chapter guide. The conclusion focuses on the evaluation design.
* Pages 3–4. Background, Framework, Design, Evaluation, Results, Discussion and Validity all begin with purpose or an example. Table 1 and the synthesis distinguish M2FD's timing question from exposure. The source audit explains why Droidware is outside the direct comparison.
* Pages 4–6. Original client, training, decomposition and strategy tables map to Tables 3–6. The former robustness summary now spans the evidence roadmap, robustness section and Tables 7–8. The exposure, primary, strategy, family and dose figures map to Figures 1, 4, 6, 7 and 8. Figures 2, 3, 5 and 9 add cohort, calibration, specificity and time context. Every exhibit has a preceding callout, caption, units where applicable and an interpretation. Arm levels are distinguished from paired differences and intervals crossing zero are retained.
* Pages 6–7. All proposed references and the relevance of versions were reviewed. FedBN is background only. No support is inferred from the title of an inaccessible paper.
* Page 10. All four priorities are reflected in R02–05, R08–15, R16–19 and R22. External deployment and accuracy of the supplied labels remain research limitations.
