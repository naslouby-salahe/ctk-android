# temp_zotero — CTK-Android bibliography audit results

Temporary file. Independent audit dated 2026-12-14; full reports in `/home/naslouby/Projects/Bibliography_Verification/`. Zotero collection: PhD Research › CTK-Android (Original Bibliography / Independently Verified References). Nothing in the manuscript was corrected.

Entries: 31. Metadata status: VERIFIED 29, ACCEPTABLE VARIATION 2.

## RE-CHECK 2026-12-14 (after your edits)
- Hemerik2026: pinpoint Section 3.6 now on Holm sentence: RESOLVED (LaTeX, PDF, DOCX).
- Galvez2021: removed from intro heterogeneity group: RESOLVED (still cited correctly in related-work).
- Arp2022: intro occurrence removed; 2 remaining occurrences, LaTeX = DOCX.
- No open items. 0 unresolved/unused keys; compiled PDF has no `[?]`; 31/31 titles in rendered reference list.
- Better BibTeX export of Original collection = repo keys 31/31.

## Per-paper results

### `Allix2016` — VERIFIED
- Title: AndroZoo: Collecting millions of Android apps for the research community
- DOI: 10.1145/2901739.2903508 (Crossref; redirect 403 dl.acm.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1145/2901739.2903508
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Allix2016-AndroZoo-orbilu.pdf (DOI in PDF) — preprint/author version: Allix2016-AndroZoo-orbilu.pdf
- Citation occurrences: 3; support: DIRECT SUPPORT ×3; evidence depth: A ×3
- Zotero item keys: original DNJG5B3F, verified ZXMNJC9W

### `Arp2014` — VERIFIED
- Title: Drebin: Effective and explainable detection of Android malware in your pocket
- DOI: 10.14722/ndss.2014.23247 (Crossref; redirect 200 www.ndss-symposium.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.14722/ndss.2014.23247
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Arp2014-DREBIN.pdf (title in first pages)
- Citation occurrences: 2; support: DIRECT SUPPORT ×2; evidence depth: A ×2
- Zotero item keys: original UXPX99WY, verified ZEGKCXKG

### `Arp2022` — VERIFIED
- Title: Dos and don'ts of machine learning in computer security
- DOI: none (n/a; redirect n/a )
- Independent source: Publisher/proceedings landing page (citation_* meta tags) — https://www.usenix.org/conference/usenixsecurity22/presentation/arp
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Arp2022-Dos-and-Donts.pdf (title in first pages)
- Citation occurrences: 3; support: CONTEXTUAL RELEVANCE ×1, DIRECT SUPPORT ×1, PARTIAL SUPPORT ×1; evidence depth: A ×2, B ×1
- Notes: USENIX Security 2022 pp. 3971-3988 confirmed on usenix.org page (citation_* tags).
- Claim check [chapter/latex/sections/introduction.tex:4]: CONTEXTUAL RELEVANCE (level A) — Source does not define or survey static-screening features; it is cited as general ML-security literature.
- Claim check [chapter/latex/sections/threats-to-validity.tex:10]: PARTIAL SUPPORT (level A) — Sampling-bias/data-snooping pitfalls support the bias concern; repackaged-relative leakage is not discussed by name.
- Zotero item keys: original URV3CUHK, verified IAAI4VHG

### `Augello2025` — VERIFIED
- Title: M2FD: Mobile malware federated detection under concept drift
- DOI: 10.1016/j.cose.2025.104361 (Crossref; redirect 200 linkinghub.elsevier.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1016/j.cose.2025.104361
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Augello2025-M2FD-unipa-repository.pdf (DOI in PDF) — preprint/author version: Augello2025-M2FD-unipa-repository.pdf
- Citation occurrences: 2; support: DIRECT SUPPORT ×2; evidence depth: A ×2
- Zotero item keys: original 5ZAT4YZE, verified 8U7R82XR

### `Ciaramella2026` — VERIFIED
- Title: A method for real-world privacy-preserving Android malware detection through federated machine learning
- DOI: 10.1016/j.infsof.2025.107892 (Crossref; redirect 200 linkinghub.elsevier.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1016/j.infsof.2025.107892
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Ciaramella2026-FedML-Android.pdf; 1-s2.0-S0950584925002319-main.pdf (DOI in PDF; DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: B ×1
- Zotero item keys: original WD3J5AI6, verified 92RSRVUV

### `Feng2025` — ACCEPTABLE VARIATION
- Title: CyberForce: A federated reinforcement learning framework for malware mitigation
- DOI: 10.1109/TDSC.2025.3547005 (Crossref; redirect 202 ieeexplore.ieee.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1109/TDSC.2025.3547005
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Feng2025-CyberForce-arxiv.pdf (title in first pages) — preprint/author version: Feng2025-CyberForce-arxiv.pdf
- Citation occurrences: 3; support: DIRECT SUPPORT ×3; evidence depth: A ×3
- Notes: Diacritics/LaTeX accents in author names (Huertas Celdrán, Sánchez Sánchez, Martínez Pérez) differ from ASCII-folded registry strings.
- Zotero item keys: original XV4BC3WX, verified QZCX44M4

### `Galvez2021` — VERIFIED
- Title: Less is more: A privacy-respecting Android malware classifier using federated learning
- DOI: 10.2478/popets-2021-0062 (Crossref; redirect 0 )
- Independent source: Crossref REST API — https://api.crossref.org/works/10.2478/popets-2021-0062
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Galvez2021-LiM.pdf (DOI in PDF)
- Citation occurrences: 2; support: CONTEXTUAL RELEVANCE ×1, DIRECT SUPPORT ×1; evidence depth: A ×1, B ×1
- **Issue:** MINOR (citation-to-claim) — weak fit in client-heterogeneity group (introduction.tex:8); no heterogeneity passage found. Optional.
- Claim check [chapter/latex/sections/introduction.tex:8]: CONTEXTUAL RELEVANCE (level A) — No passage on client heterogeneity/non-IID located (searched heterogene*, non-IID); LiM mentions heterogeneous ensemble learners only.
- Zotero item keys: original AWNSB6HT, verified IP4P8NPV

### `Haque2026` — VERIFIED
- Title: LAMDA: A longitudinal Android malware benchmark for concept drift analysis
- DOI: none (n/a; redirect n/a )
- Independent source: ICLR proceedings page (citation_* meta tags) — https://proceedings.iclr.cc/paper_files/paper/2026/hash/e25858a93f4efc2efb1391f4169c7c81-Abstract-Conference.html
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Haque2026-LAMDA-ICLR.pdf; Haque2025-LAMDA-arxiv.pdf (title in first pages; title in first pages) — preprint/author version: Haque2025-LAMDA-arxiv.pdf
- Citation occurrences: 6; support: DIRECT SUPPORT ×6; evidence depth: A ×6
- Notes: Final ICLR 2026 version (proceedings.iclr.cc, vol 2026, pp. 139836-139865). Local PDFs include the ICLR version and the 2025 arXiv v1.
- Zotero item keys: original Z9FM6CHV, verified V3FL4BQE

### `Ishfaq2026` — VERIFIED
- Title: A distributed framework for zero-day malware detection using federated ensemble models
- DOI: 10.1371/journal.pone.0339907 (Crossref; redirect 200 journals.plos.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1371/journal.pone.0339907
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Ishfaq2026-ZeroDay-FedEnsemble.pdf; A_distributed_framework_for_zero-day_malware_detec.pdf (DOI in PDF; DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original XEW3T4Z9, verified QR6Z58GJ

### `Jiang2022` — VERIFIED
- Title: FedHGCDroid: An adaptive multi-dimensional federated learning for privacy-preserving Android malware classification
- DOI: 10.3390/e24070919 (Crossref; redirect 200 www.mdpi.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.3390/e24070919
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Jiang2022-FedHGCDroid.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original NZ6PZCIF, verified FZ2ZLH5R

### `Kamol2026` — VERIFIED
- Title: McNdroid: A longitudinal multimodal benchmark for robust drift detection in Android malware
- DOI: 10.48550/arXiv.2605.06894 (DataCite; redirect 200 arxiv.org)
- Independent source: DataCite REST API — https://api.datacite.org/dois/10.48550/arXiv.2605.06894
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Kamol2026-McNdroid.pdf (title in first pages)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Notes: arXiv preprint only (no journal_ref); no published version found.
- Zotero item keys: original PHM57GR4, verified 859PVFPX

### `Lee2023` — VERIFIED
- Title: Distributed detection of malicious Android apps while preserving privacy using federated learning
- DOI: 10.3390/s23042198 (Crossref; redirect 200 www.mdpi.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.3390/s23042198
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Lee2023-SensorsFL.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original W48NSEVI, verified SLAM5UGB

### `Li2020` — VERIFIED
- Title: Federated optimization in heterogeneous networks
- DOI: none (n/a; redirect n/a )
- Independent source: Publisher/proceedings landing page (citation_* meta tags) — https://proceedings.mlsys.org/paper_files/paper/2020/hash/1f5fe83998a09396ebe6477d9475ba0c-Abstract.html
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Li2020-FedProx.pdf (title in first pages)
- Citation occurrences: 3; support: DIRECT SUPPORT ×3; evidence depth: A ×3
- Zotero item keys: original P7YNG7QK, verified NRN2EJF4

### `Li2021` — VERIFIED
- Title: FedBN: Federated learning on non-IID features via local batch normalization
- DOI: none (n/a; redirect n/a )
- Independent source: DataCite (arXiv 2102.07623; arXiv comment "Accepted at ICLR 2021"; OpenReview/DBLP blocked by bot challenge) — https://api.datacite.org/dois/10.48550/arXiv.2102.07623
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Li2021-FedBN.pdf (title in first pages)
- Citation occurrences: 2; support: DIRECT SUPPORT ×2; evidence depth: A ×2
- Notes: ICLR 2021 venue corroborated by OpenAlex (OpenReview URL id=6YEQUn0QICG indexed as ICLR conference paper) and arXiv comment; OpenReview/DBLP blocked automated access (bot challenge, not bypassed).
- Zotero item keys: original Z2DPPYCG, verified LV7JTYAS

### `Mariconti2017` — VERIFIED
- Title: MaMaDroid: Detecting Android malware by building Markov chains of behavioral models
- DOI: 10.14722/ndss.2017.23353 (Crossref; redirect 200 www.ndss-symposium.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.14722/ndss.2017.23353
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Mariconti2017-MaMaDroid-ndss.pdf; Mariconti2017-MaMaDroid-arxiv.pdf (DOI in PDF; title in first pages) — preprint/author version: Mariconti2017-MaMaDroid-arxiv.pdf
- Citation occurrences: 2; support: DIRECT SUPPORT ×2; evidence depth: A ×2
- Zotero item keys: original W6YWHB38, verified 6FSL8AWA

### `McMahan2017` — VERIFIED
- Title: Communication-efficient learning of deep networks from decentralized data
- DOI: none (n/a; redirect n/a )
- Independent source: Publisher/proceedings landing page (citation_* meta tags) — https://proceedings.mlr.press/v54/mcmahan17a.html
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: McMahan2017-FedAvg.pdf (title in first pages)
- Citation occurrences: 3; support: DIRECT SUPPORT ×3; evidence depth: A ×3
- Zotero item keys: original KPD5CAEY, verified 3XSM8KS4

### `Ongun2025` — VERIFIED
- Title: CELEST: Federated learning for globally coordinated threat detection
- DOI: 10.1109/TIFS.2025.3614442 (Crossref; redirect 202 ieeexplore.ieee.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1109/TIFS.2025.3614442
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Ongun2025-CELEST-arxiv.pdf (title in first pages) — preprint/author version: Ongun2025-CELEST-arxiv.pdf
- Citation occurrences: 3; support: DIRECT SUPPORT ×3; evidence depth: A ×3
- Zotero item keys: original QJNPYK3Z, verified BV3DIGEP

### `Patel2026` — VERIFIED
- Title: FL-MalDrift: A federated learning framework for malware detection under local concept drift
- DOI: 10.1038/s41598-025-31592-z (Crossref; redirect 200 www.nature.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1038/s41598-025-31592-z
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Patel2025-FL-MalDrift.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Notes: Sci Rep 16(1):1821; online 2025-12, volume year 2026 (bib 2026).
- Zotero item keys: original D46JD38Y, verified LPLDB7II

### `Pendlebury2019` — VERIFIED
- Title: TESSERACT: Eliminating experimental bias in malware classification across space and time
- DOI: none (n/a; redirect n/a )
- Independent source: Publisher/proceedings landing page (citation_* meta tags) — https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Pendlebury2019-TESSERACT.pdf; Pendlebury2019-TESSERACT-erratum.pdf (title in first pages; title in first pages)
- Citation occurrences: 3; support: DIRECT SUPPORT ×2, CONTEXTUAL RELEVANCE ×1; evidence depth: A ×2, B ×1
- Claim check [chapter/latex/sections/threats-to-validity.tex:16]: CONTEXTUAL RELEVANCE (level B) — TESSERACT enforces temporal consistency; the "overlapping periods in grouped splits" caveat is the chapter's own.
- Zotero item keys: original SBSBS3EZ, verified SEJF33ZV

### `Popoola2022` — VERIFIED
- Title: Federated deep learning for zero-day botnet attack detection in IoT-edge devices
- DOI: 10.1109/JIOT.2021.3100755 (Crossref; redirect 202 ieeexplore.ieee.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1109/JIOT.2021.3100755
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Popoola2022-FDL-ZeroDay-aam.pdf (title in first pages)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original 8V39Y5LF, verified 5356258Z

### `Sebastian2020` — VERIFIED
- Title: AVClass2: Massive malware tag extraction from AV labels
- DOI: 10.1145/3427228.3427261 (Crossref; redirect 403 dl.acm.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1145/3427228.3427261
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Sebastian2020-AVClass2-arxiv.pdf (DOI in PDF) — preprint/author version: Sebastian2020-AVClass2-arxiv.pdf
- Citation occurrences: 3; support: DIRECT SUPPORT ×2, CONTEXTUAL RELEVANCE ×1; evidence depth: B ×3
- Claim check [chapter/latex/sections/threats-to-validity.tex:10]: CONTEXTUAL RELEVANCE (level B) — Chapter statement about its own labels; AVClass2 is cited as the labelling tool.
- Zotero item keys: original CG7PILKD, verified SGGGMAUI

### `Shao2026` — ACCEPTABLE VARIATION
- Title: Objective mismatch in federated learning under missing class support
- DOI: 10.1587/transfun.2026EAP1060 (Crossref; redirect 200 www.jstage.jst.go.jp)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1587/transfun.2026EAP1060
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Shao2026-MissingClassSupport-final.pdf; Shao2026-MissingClassSupport-jstage.pdf (DOI in PDF; DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Notes: Last author is stored as family "Wai Shiang"/given "Cheah" (matches the paper header); Crossref splits family "Shiang". Name-order convention only.
- Zotero item keys: original VBV8MUBM, verified 5NG4N87B

### `Sabbah2026` — VERIFIED
- Title: Understanding concept drift with deprecated permissions in Android malware detection
- DOI: 10.1109/TDSC.2026.3682216 (Crossref; redirect 202 ieeexplore.ieee.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1109/TDSC.2026.3682216
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Sabbah2026-DeprecatedPermissions-TDSC-arxiv.pdf (title in first pages) — preprint/author version: Sabbah2026-DeprecatedPermissions-TDSC-arxiv.pdf
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original N5SKZ9VD, verified JWEKBNGS

### `Khreasat2026` — VERIFIED
- Title: Drift-aware federated continual learning for privacy-preserving Android malware intrusion detection
- DOI: 10.1109/ACCESS.2026.3732173 (Crossref; redirect 202 ieeexplore.ieee.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1109/ACCESS.2026.3732173
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Khreasat2026-DriftAwareFCL-IEEEAccess.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original TB3SL3SY, verified 7NQ2YYGS

### `Patel2026b` — VERIFIED
- Title: Federated drift-resilient Android malware detection through lightweight bytecode imaging
- DOI: 10.1007/s10791-026-10818-2 (Crossref; redirect 200 link.springer.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1007/s10791-026-10818-2
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Patel2026b-FedDriftBytecode-DiscoverComputing.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original 5W5T3IT3, verified FBJQG343

### `Liu2026` — VERIFIED
- Title: Federated multimodal malware classification under non-IID data
- DOI: 10.1186/s42400-026-00630-2 (Crossref; redirect 200 link.springer.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1186/s42400-026-00630-2
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: s42400-026-00630-2.pdf; Liu2026-FedMultimodalMalware-Cybersecurity.pdf (DOI in PDF; DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original QTTNACGT, verified 69GT4AN9

### `Ciaramella2026b` — VERIFIED
- Title: An explainable privacy-preserving method for mobile malware detection through federated machine learning
- DOI: 10.1007/s10207-026-01268-4 (Crossref; redirect 200 link.springer.com)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.1007/s10207-026-01268-4
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Ciaramella2026b-ExplainableFL-IJIS.pdf (DOI in PDF)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Zotero item keys: original JIIA8XBA, verified WPJJQXPN

### `Darwish2025` — VERIFIED
- Title: FedP3E: Privacy-preserving prototype exchange for non-IID IoT malware detection in cross-silo federated learning
- DOI: 10.48550/arXiv.2507.07258 (DataCite; redirect 200 arxiv.org)
- Independent source: DataCite REST API — https://api.datacite.org/dois/10.48550/arXiv.2507.07258
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Darwish2025-FedP3E-arxiv.pdf (title in first pages) — preprint/author version: Darwish2025-FedP3E-arxiv.pdf
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: A ×1
- Notes: arXiv preprint only; no published version found.
- Zotero item keys: original AFEIUFL7, verified PTD5G8KG

### `Hemerik2026` — VERIFIED
- Title: Multiple testing
- DOI: 10.48550/arXiv.2606.26781 (DataCite; redirect 200 arxiv.org)
- Independent source: DataCite REST API — https://api.datacite.org/dois/10.48550/arXiv.2606.26781
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Hemerik2026-MultipleTesting-arxiv.pdf (title in first pages) — preprint/author version: Hemerik2026-MultipleTesting-arxiv.pdf
- Citation occurrences: 1; support: MISATTRIBUTED ×1; evidence depth: A ×1
- **Issue:** MINOR (citation-to-claim) — pinpoint Section 3.6 is Holm FWER method; attached to Wilcoxon signed-rank sentence (evaluation-protocol.tex:55; DOCX too). Move cite or use signed-rank source.
- Notes: arXiv preprint (lecture notes) v1 2026-06-25.
- Claim check [chapter/latex/sections/evaluation-protocol.tex:55]: MISATTRIBUTED (level A) — Pinpoint "Section 3.6" is "FWER control with Holm's method" in the arXiv v1 table of contents; the text contains no "Wilcoxon" or "signed-rank". The cited sentence is about the exact null distribution of the Wilcoxon signed-rank test.
- Zotero item keys: original XII8HJNV, verified GGVJ5QNF

### `Zhang2026` — VERIFIED
- Title: Bootstrap-based confidence intervals: Methods, applications, and challenges
- DOI: 10.54097/vjc27n10 (Crossref; redirect 200 drpress.org)
- Independent source: Crossref REST API — https://api.crossref.org/works/10.54097/vjc27n10
- Integrity: Crossref updates 0; OpenAlex retracted False; Retraction Watch hit no
- PDF: Zhang2026-BootstrapCI-review-MMAA.pdf (title in first pages)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: B ×1
- Zotero item keys: original TNJSZYZ9, verified D67BNEJI

### `Augello2026` — VERIFIED
- Title: Federated learning for robust malware detection under noisy labels and malicious Sybils
- DOI: none (n/a; redirect n/a )
- Independent source: CEUR-WS.org Vol-4198 table of contents — https://ceur-ws.org/Vol-4198/
- Integrity: Crossref updates n/a; OpenAlex retracted n/a; Retraction Watch hit no
- PDF: Augello2026-RobustFL-NoisyLabels-Sybils-CEUR.pdf (title in first pages)
- Citation occurrences: 1; support: DIRECT SUPPORT ×1; evidence depth: B ×1
- Notes: CEUR-WS Vol-4198 TOC lists the paper; pages not given by CEUR.
- Zotero item keys: original 4K9HMZTU, verified 43GM8X55
