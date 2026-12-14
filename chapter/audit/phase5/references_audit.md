# Reference and claim audit

## Scope and decision

Retain the 31 author-supplied works. The [book call](https://www.igi-global.com/publish/call-for-papers/call-details/10325) counts references and related readings in its 10,000-word minimum. Neither the call nor the repository's proposal, migration requirements, or reviewer report establishes a 10–30 limit. The [IGI book checklist](https://www.igi-global.com/publish/contributor-resources/before-you-write/) limits **additional reading** to ten items. This chapter has none. If separate private instructions impose a cap, the authors should reconcile that instruction with the editors. The peripheral explainability comparison would be the least costly item to omit together with its source. No essential evidence depends on it.

The [inventory](../../references_pdf/reference-inventory.csv) supplies exact filenames, records, rights notes and version links. All 38 local PDFs matched their SHA-256 hashes and page counts across 41 inventory rows. All 31 cited works have local text, including author versions where the publisher edition is unavailable. The three absent files are uncited works. No additional downloads into the repository or redistribution of third-party PDFs were needed.

The baseline at `8087480` contained 50 citation commands citing 58 keys with repetition. All 31 distinct keys resolved both ways. Earlier counts of 26 sources or 28 local PDFs predate later revisions. The final build and format comparison are recorded in [manuscript parity](manuscript_parity.md).

## Source checks

The audit compared titles, author order and names, dates, publication types, venues and available volume, issue, locator and identifier fields against 21 Crossref DOI records, three DataCite DOI records with arXiv abstracts, and seven conference records. Local bylines and text were checked separately. The links below identify the verified editions. The table describes the supported use of each source, without reproducing a bibliography.

| Author key and record | Verification and scope |
|---|---|
| [Allix2016](https://doi.org/10.1145/2901739.2903508) | MSR, 468–471. AndroZoo collection and metadata. CTK linkage counts come from its own data records. |
| [Arp2014](https://doi.org/10.14722/ndss.2014.23247) | NDSS 2014. Drebin static indicators and linear classification. |
| [Arp2022](https://www.usenix.org/conference/usenixsecurity22/presentation/arp) | USENIX Security, 3971–3988. Evaluation pitfalls and leakage in security ML. |
| [Augello2025](https://doi.org/10.1016/j.cose.2025.104361) | Computers & Security 152, 104361. M2FD §§4–5 tests ordered chunks before updates and compares retraining strategies. |
| [Augello2026](https://ceur-ws.org/Vol-4198/) | CEUR 4198, paper 5. Label noise and Sybil robustness under a distinct threat model. |
| [Ciaramella2026](https://doi.org/10.1016/j.infsof.2025.107892) | Information and Software Technology 189, 107892. Central and federated APK image models. January issue governs year. |
| [Ciaramella2026b](https://doi.org/10.1007/s10207-026-01268-4) | International Journal of Information Security 25(3), 102. Activation maps and explainability. |
| [Darwish2025](https://arxiv.org/abs/2507.07258) | Preprint. FedP3E exchanges class prototypes in IoT. Distinguish missing classes from positive-class subgroups. |
| [Feng2025](https://doi.org/10.1109/TDSC.2025.3547005) | IEEE TDSC 22(4), 4398–4411. CyberForce, detailed check below. |
| [Galvez2021](https://doi.org/10.2478/popets-2021-0062) | PoPETs 2021(4), 96–116. LiM privacy assumptions and adversary analysis. |
| [Haque2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/e25858a93f4efc2efb1391f4169c7c81-Abstract-Conference.html) | ICLR proceedings. LAMDA Appendix A confirms 1,008,381 APKs, 369,906 malicious and 638,475 benign. Methods describe AVClass2 processing and submission dates. Use the released feature files for the executed design. |
| [Hemerik2026](https://arxiv.org/abs/2606.26781) | Lecture notes on arXiv, §3.6. Holm step-down control. Applies to the declared family only. |
| [Ishfaq2026](https://doi.org/10.1371/journal.pone.0339907) | PLOS One 21(1), e0339907. Table 9 reports leave-one-family-out detection. |
| [Jiang2022](https://doi.org/10.3390/e24070919) | Entropy 24(7), 919. FedHGCDroid combines statistical and graph representations in heterogeneous classification. |
| [Kamol2026](https://arxiv.org/abs/2605.06894) | Preprint. McNdroid's longitudinal modalities motivate alignment. Cohort dimensions require the CTK files. |
| [Khreasat2026](https://doi.org/10.1109/ACCESS.2026.3732173) | IEEE Access 14, 140130–140145. Drift-aware continual learning, adaptive communication. |
| [Lee2023](https://doi.org/10.3390/s23042198) | Sensors 23(4), 2198. IID, non-IID and unbalanced Android partitions. |
| [Li2020](https://proceedings.mlsys.org/paper_files/paper/2020/hash/1f5fe83998a09396ebe6477d9475ba0c-Abstract.html) | MLSys 2, 429–450. FedProx proximal regularization. |
| [Li2021](https://www.ikim.uk-essen.de/publications) | ICLR 2021. Local batch normalization in FedBN, a literature comparator only. OpenReview challenged direct access. The conference PDF and institutional DBLP record confirm forum ID 6YEQUn0QICG. |
| [Liu2026](https://doi.org/10.1186/s42400-026-00630-2) | Cybersecurity 9(1), 197. Multimodal, heterogeneous malware classification outside the Android experiment. |
| [Mariconti2017](https://doi.org/10.14722/ndss.2017.23353) | NDSS 2017. MaMaDroid builds Markov features from abstracted API sequences obtained statically. |
| [McMahan2017](https://proceedings.mlr.press/v54/mcmahan17a.html) | PMLR 54, 1273–1282. FedAvg local updates and sample-weighted aggregation. PDF confirms H. Brendan and Agüera y Arcas. |
| [Ongun2025](https://doi.org/10.1109/TIFS.2025.3614442) | IEEE TIFS 20, 10434–10448. CELEST, detailed check below. |
| [Patel2026](https://www.nature.com/articles/s41598-025-31592-z) | Scientific Reports 16(1), 1821. FL-MalDrift. Crossref's December 2025 online date precedes the 2026 volume. The PDF and publisher citation use 2026. |
| [Patel2026b](https://doi.org/10.1007/s10791-026-10818-2) | Discover Computing 29(1), 895. Era-based client split and bytecode imaging. |
| [Pendlebury2019](https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury) | USENIX Security, 729–746. TESSERACT spatial and temporal bias. No dependence on the equation covered by its erratum. |
| [Popoola2022](https://doi.org/10.1109/JIOT.2021.3100755) | IEEE IoT Journal 9(5), 3930–3944. Tables II–V show attack types missing from particular devices. Peers may have examples. |
| [Sabbah2026](https://doi.org/10.1109/TDSC.2026.3682216) | IEEE TDSC 23(4), 8292–8306. [Author version](https://arxiv.org/abs/2507.22231) reports limited effects of permission deprecation on the evaluated models. |
| [Sebastian2020](https://doi.org/10.1145/3427228.3427261) | ACSAC, 42–53. AV label normalization. No CTK-specific label accuracy estimate. |
| [Shao2026](https://doi.org/10.1587/transfun.2026EAP1060) | IEICE E109.A(11), 1811–1820. Missing class support and possible bias despite convergence. Theory does not establish a CTK family effect. |
| [Zhang2026](https://doi.org/10.54097/vjc27n10) | Mathematical Modeling and Algorithm Application 9(2), 16–22. Secondary account of BCa in §3.2. The actual seed procedure is determined by CTK code. |

## Direct comparisons and reviewer suggestions

* [CELEST v3](https://arxiv.org/abs/2205.11459v3), §IV-B, Table III and Figure 3, assigns distinct traffic types to two universities, splits each type 80/20 and reports local and global PR-AUC for a locally absent type plus global FPR at 90% recall. The table gives no same-type, all-absent counterarm or matched total fit volumes.
* [CyberForce v4](https://arxiv.org/abs/2308.05978v4), §V-B, Tables IX–X and Figures 4–5, varies the proportion of agents missing a type up to all agents, uses a shared episode schedule, and evaluates mitigation actions. Related-type tests merit explicit credit. The cited protocol does not report matched replacement of omitted examples. These locators apply to the author manuscripts. The journal metadata was checked separately. Neither comparison establishes worldwide priority.
* The reviewer’s FedBN, FedHGCDroid, Lee and M2FD suggestions are represented. [Droidware](https://www.sciencedirect.com/science/article/pii/S0952197626019226) is relevant to security hardening. The publisher preview does not establish each exposure condition and no local full text was available. The [Bi et al. record](https://arxiv.org/abs/2404.05130) remains an arXiv preprint in the sources checked. The prior author decision in [literature verification](../literature-verification.md) excluded both. The robustness and heterogeneity discussion has separately supported sources. Neither excluded study supplies a basis for an absence claim.

## APA and author verification

The original bibliography uses author–date citations, DOI URLs, journal and volume italics, full bylines and hanging indents. Distinguish T. Li from X. Li and the Ciaramella and Patel groups by their differing coauthors. The trailing b in two source keys is internal. Compound names follow the PDF bylines, including Cheah WAI SHIANG and the CyberForce byline. Crossref splits several of these names differently but the ordered names agree. The AVClass2 capitalization follows the software styling, while the ACM record uses AVclass2.

The earlier B04 finding was reproducible in the installed biblatex-apa style. The [upstream biblatex-apa](https://ctan.org/pkg/biblatex-apa) 9.21 addinfo1 macro was tested on the unmodified bibliography in a separate build. It restores volume before pages for Li2020 and McMahan2017. Author review of the final reference-manager output remains necessary under [IGI integrity guidance](https://www.igi-global.com/publish/contributor-resources/before-you-write/), which discourages AI generation or alteration of references. No source was generated, added or replaced in this audit.
