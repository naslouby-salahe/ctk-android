# Pangram-flagged passages — Phrasly revision (temporary working file)

Source report: Pangram analysis 0f4e3537 (84% AI, reported). Phrasly settings: Ultra, Gentle, Academic.

Original text is taken from the Word manuscript (the file Pangram analysed) with author–year citations and inline math as plain text; the LaTeX location is the matching passage in `chapter/latex`. Updated versions are the unedited Phrasly output.


---

### Passage 001 — Abstract

**Source file:** `chapter/latex/sections/abstract.tex` (lines 3–3)

**Location:** Abstract, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> A gain over local training cannot establish whether a federated malware detector benefited from peers’ examples of the missing families. CTK-Android evaluates complementary threat knowledge by withholding selected Android malware families from target clients and varying their availability at peers under fixed training budgets. Across four market and era domains and ten paired seeds, federated averaging improved federation-wide unseen-family recall by 11.96 percentage points with peer exposure (95% confidence interval [9.15, 15.21]) at a nominal 5% false-positive rate. Residual collaboration contributed an uncertain 1.51 points. The exposure gain persisted with matched replacements, whereas exposure to unrelated families yielded little benefit. Yet nonhidden-malware recall fell by 3.61 points relative to local training. Evaluating complementary coverage alongside detection losses reveals what collaboration adds and what clients may sacrifice.

**Updated Phrasly version:**

> It would be inconclusive if the federated model simply outperformed local models. To test whether other clients' knowledge of these hidden families was useful, CTK-Android withholds one or more families from subsets of clients, while varying the number of other clients trained on them. For all combinations of four markets and eras, and the average over 10 seeds, allowing up to half of peers to be trained on these families increased overall recall of hidden families by 11.96% (95% CI 9.15 to 15.21) when operating at approximately 5% FPR. There was a further, less certain increase of 1.51% when all peers were trained on hidden families. Similar increases were observed when equivalent numbers of other families were substituted. As expected, training peers on a range of other, nonhidden families gave only marginal increases. However, recall of nonhidden families decreased on average by 3.61% compared with local training. It is useful to consider both the additional families detected and those detected less well.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
It would be inconclusive if the federated model simply outperformed local models. To test whether other clients' knowledge of locally hidden families was useful, CTK-Android withholds selected Android malware families from target clients while varying peer exposure under fixed training budgets. Across four market and era domains and ten paired seeds, federated averaging improved federation-wide unseen-family recall by 11.96 percentage points with peer exposure (95\% confidence interval [9.15, 15.21]) at a nominal 5\% false-positive rate. Residual collaboration contributed an uncertain 1.51 points. Similar exposure gains were observed with matched replacements. Training peers on a range of other, nonhidden families gave only marginal increases. However, recall of nonhidden malware decreased on average by 3.61 points compared with local training. It is useful to consider both the additional families detected and those detected less well.
~~~

**Corrections and rationale:** Restored fixed budgets, paired domains, FedAvg endpoint, absolute units, residual comparator and matched control within the abstract limit. Clarified the opening reference to hidden families.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 002 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 4–4)

**Location:** Introduction, paragraph 1 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Android application markets and security services encounter different malware families at different times. A detector trained on thousands of Android application packages (APKs) may have seen no examples of a family already circulating elsewhere. Static screening uses permissions, components and code properties without executing the application (Arp et al., 2014, 2022; Mariconti et al., 2017). If malware distributions shift, performance can deteriorate despite good initial test results (Haque et al., 2026; Pendlebury et al., 2019). An unseen family may nevertheless resemble known malware closely enough for detection.

**Updated Phrasly version:**

> Different Android markets and virus scan providers will detect differing sets of malware families at any time. After training on thousands of APKs, a client may have no training examples from one or more families currently in the wild. Most approaches analyze various attributes of the APK, such as requested permissions, declared components and other characteristics, without running the code (Arp et al., 2014, 2022; Mariconti et al., 2017). Changes in the prevalence and types of malware will lead to degraded performance (Haque et al., 2026; Pendlebury et al., 2019), although new families may be very similar to existing ones.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Different Android markets and virus scan providers may encounter differing sets of malware families at any time. After training on thousands of Android application packages (APKs), a client may have no training examples from one or more families currently in the wild. Static screening approaches analyze various attributes of the APK, such as requested permissions, declared components and other characteristics, without running the code \parencite{Arp2014,Mariconti2017,Arp2022}. Changes in the prevalence and types of malware can lead to degraded performance \parencite{Pendlebury2019,Haque2026}, although new families may be very similar to existing ones.
~~~

**Corrections and rationale:** Defined APKs and limited the claims to static screening and possible degradation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 003 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 6–6)

**Location:** Introduction, paragraph 2 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> AndroZoo collects applications from many sources, and LAMDA provides labeled features across collection periods (Allix et al., 2016; Haque et al., 2026). An operator observing only one stream may therefore have much to gain from a second operator’s coverage. Training volume alone gives little indication of which partner would help or what the local detector might sacrifice at its chosen alert rate.

**Updated Phrasly version:**

> As AndroZoo aggregates APKs from a range of sources and LAMDA extracts features for several time periods (Allix et al., 2016; Haque et al., 2026), it seems likely that another client monitoring a different subset would detect many additional families. There is no obvious way from the number of training examples available to predict which other clients would be most beneficial, nor the consequent effect on other detection rates.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
As AndroZoo aggregates APKs from a range of sources and LAMDA extracts features for several time periods \parencite{Allix2016,Haque2026}, another client monitoring a different subset may offer additional family coverage. There is no obvious way from the number of training examples available to predict which other clients would be most beneficial, nor the consequent effect on other detection rates at the chosen alert rate.
~~~

**Corrections and rationale:** Peer coverage is possible, with trade-offs at the chosen operating point.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 004 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 8–8)

**Location:** Introduction, paragraph 3 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> In federated learning, participants train on their own data and combine model updates without centrally pooling raw applications (McMahan et al., 2017). Diverse distributions can produce conflicting local objectives and uneven client performance (Gálvez et al., 2021; T. Li et al., 2020; X. Li et al., 2021). A federated model sees a broader mix of benign applications and malware through these updates, follows a different optimization schedule and may assign very different scores near the decision boundary. Even at the same nominal false-positive rate (FPR), separate calibration can change which applications are flagged. Higher recall on a locally unseen family might therefore arise even if no peer had seen it.

**Updated Phrasly version:**

> With federated averaging, each client trains only on its own set of applications, but learns from aggregated parameters of others (McMahan et al., 2017). Heterogeneity between clients will lead to differing optimal models and to variation in local model quality (Gálvez et al., 2021; T. Li et al., 2020; X. Li et al., 2021). As described above, the federated model will be trained on a wider variety of benign and malicious applications. It will have a different training history, and so may give substantially higher or lower scores to applications close to the threshold. Thus, even with an equivalent target FPR, quite different sets of applications could be classified as positive. It is therefore possible to get improved recall of hidden families without any peer being trained on them.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
With federated averaging, each client trains only on its own set of applications, but learns from aggregated parameters without pooling raw applications centrally \parencite{McMahan2017}. Heterogeneity between clients can lead to differing optimal models and to variation in local model quality \parencite{Li2020,Li2021,Galvez2021}. The federated model will be trained on a wider variety of benign and malicious applications. It will have a different training history, and so may give substantially higher or lower scores to applications close to the threshold. Thus, even with separate calibration at an equivalent target false-positive rate (FPR), quite different sets of applications could be classified as positive. It is therefore possible to get improved recall of hidden families without any peer being trained on them.
~~~

**Corrections and rationale:** Restored locality, calibration and conditional heterogeneity. Defined FPR.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 005 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 10–10)

**Location:** Introduction, paragraph 4 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Consider a market that has received malicious applications from several advertising families. A second market may contribute examples of a missing family, or merely a wider range of applications with related permissions. Either contribution could move previously missed applications above threshold. Comparing only local and federated recall gives the same answer whenever the two routes yield the same number of detections. The distinction matters when deciding whether another collection stream is worth including.

**Updated Phrasly version:**

> One market will have been infected with applications from a number of different families. Another market may supply some applications from an absent family, or simply more applications with similar permission requests. In either case, this may cause further applications to exceed threshold. So local and federated-only comparisons will be indistinguishable if they detect equal numbers of applications. However, it is desirable to know if additional streams would be beneficial.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
One market may have received malicious applications from a number of different advertising families. Another market may supply some applications from an absent family, or simply more applications with similar permission requests. In either case, this may cause further applications to exceed threshold. So comparing local and federated recall alone cannot distinguish these routes if they yield equal numbers of detections. However, it is desirable to know if additional streams would be beneficial.
~~~

**Corrections and rationale:** The market receives malicious apps. The contrast concerns two routes to equal gains.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 006 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 12–12)

**Location:** Introduction, paragraph 5 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> CTK-Android measures complementary threat knowledge (CTK) as the incremental recall contrast associated with controlled peer exposure. With the assigned family withheld from its target, peers may train on it in one arm (peer present) and cannot in the other (absent everywhere). Both arms evaluate the same held-out family cases at a common nominal operating point. The difference between collaboration under joint absence and local training measures residual pooling. This comparison separates the exposure increment from changes that accompany collaboration even without relevant examples.

**Updated Phrasly version:**

> CTK-Android is defined as the increase in recall due to controlled exposure to other clients' data. The family of interest will be absent from the market under test, but present for some peers in one condition, and absent from all others in the second. All clients are then tested against the same set of applications from the family of interest, at some chosen nominal FPR. Subtraction of the all-absent condition therefore isolates the effect of pooling additional clients. In turn, subtraction of local-only identifies any effect due to federation per se.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
CTK-Android measures \emph{complementary threat knowledge} (CTK) as the incremental recall contrast associated with controlled peer exposure. The family of interest will be absent from the target's training data, but present for some peers in one condition, and absent from all clients in the second. Both arms are then tested against the same held-out set of applications from the family of interest, at some chosen nominal FPR. Subtracting recall under joint absence from recall with peer presence gives CTK. The difference between collaboration under joint absence and local training measures \emph{residual pooling}.
~~~

**Corrections and rationale:** Restored CTK definition, target exclusion and both subtractions. The update reversed the contrasts.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 007 — Introduction

**Source file:** `chapter/latex/sections/introduction.tex` (lines 14–14)

**Location:** Introduction, paragraph 6 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> CELEST evaluates malicious web traffic withheld locally, and CyberForce varies attack availability across agents, including complete absence (Feng et al., 2025; Ongun et al., 2025). CTK-Android pairs these kinds of exposure conditions within the positive class of a binary Android detector. The methodological contribution lies in controlling family availability, training budgets, evaluation populations and calibration rules together, then testing competing explanations for the recall differences.

**Updated Phrasly version:**

> Similar approaches have been taken for malicious websites (CELEST) and for varying the availability of different attacks to clients, down to none available (CyberForce) (Feng et al., 2025; Ongun et al., 2025). Here, the different exposure scenarios are applied to members of the positive class for a 2-class problem on Android. The novelty is therefore the simultaneous control over the number and identity of available families, number of training examples, test sets, and calibration. Various hypotheses can then be tested to account for observed changes in recall.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Similar approaches have been taken for locally withheld malicious web traffic (CELEST) and for varying the availability of different attacks to clients, down to none available (CyberForce) \parencite{Ongun2025,Feng2025}. Here, the different exposure scenarios are paired and applied to members of the positive class for a 2-class problem on Android. The methodological contribution is therefore the simultaneous control over the availability of selected families, number of training examples, test sets, and calibration. Various hypotheses can then be tested to account for observed changes in recall.
~~~

**Corrections and rationale:** Specified web traffic, paired arms and the actual methodological contribution.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 008 — Introduction › Research Questions

**Source file:** `chapter/latex/sections/introduction.tex` (lines 19–19)

**Location:** Introduction › Research Questions, paragraph 1 of 4 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> To what extent does peer exposure to locally unseen malware families improve federated detection recall beyond generic pooling effects? Paired decomposition, natural scarcity and specificity controls address this question.

**Updated Phrasly version:**

> How much additional recall can be expected from peers exposed to absent families? This is addressed by pairing, lack of available families, and a range of specificity tests.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
\emph{How much additional recall can be expected from peers exposed to locally absent families beyond generic pooling effects?} This is addressed by paired decomposition, natural scarcity, and a range of specificity tests.
~~~

**Corrections and rationale:** Restored the incremental contrast and natural scarcity control.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 009 — Introduction › Research Questions

**Source file:** `chapter/latex/sections/introduction.tex` (lines 20–20)

**Location:** Introduction › Research Questions, paragraph 2 of 4 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> How do complementary threat knowledge gains vary across malware families, client domains, and learning strategies? Learner and subgroup comparisons locate gains and losses.

**Updated Phrasly version:**

> What variation of CTK would be expected between different families, clients, and training conditions? These are compared directly.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
\emph{What variation of CTK would be expected between different families, clients, and learning strategies?} These are compared directly.
~~~

**Corrections and rationale:** Identified the learning strategy comparison.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 010 — Introduction › Research Questions

**Source file:** `chapter/latex/sections/introduction.tex` (lines 21–21)

**Location:** Introduction › Research Questions, paragraph 3 of 4 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> What trade-offs arise between unseen-family detection, nonhidden-malware recall, and false-positive rates? Paired operating outcomes assess these costs.

**Updated Phrasly version:**

> At what cost to recall of other, non-hidden malicious applications, and to FPR? These can all be read off from paired conditions.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
\emph{At what cost to recall of other, nonhidden malicious applications and to FPR does unseen-family detection improve?} These can all be read off from paired conditions.
~~~

**Corrections and rationale:** Completed the question and identified the detection benefit.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 011 — Introduction › Research Questions

**Source file:** `chapter/latex/sections/introduction.tex` (lines 22–23)

**Location:** Introduction › Research Questions, paragraph 4 of 4 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> How robust are complementary exposure gains to changes in family selection, peer exposure dose, feature representation, and evaluation protocol? Replication and design extensions test sensitivity.

**Updated Phrasly version:**

> How sensitive are these effects to the choice of absent families, the amount exposed by peers, the features used, and other aspects of the protocol? Various repeats and extensions are undertaken.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
\emph{How sensitive are these effects to the choice of absent families, the peer exposure dose, the features used, and other aspects of the protocol?} Various repeats and extensions are undertaken.
~~~

**Corrections and rationale:** Clarified training exposure.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 012 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 28–28)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 1 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Identity-aware splits and matched training budgets distinguish complementary exposure from residual collaboration across four domains.

**Updated Phrasly version:**

> Clients are split to be balanced over family identities, and allowed equal numbers of training examples, for all domains.

**Status:** Completed

**Integration:** E — Original retained

**Final LaTeX span:**

~~~latex
Identity-aware splits and matched training budgets distinguish complementary exposure from residual collaboration across four domains.
~~~

**Corrections and rationale:** The single sentence invents family-balanced client splits and loses the distinction between exposure and residual collaboration.

**LaTeX:** Original retained and compiled. **Word:** Original confirmed unchanged. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 013 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 29–29)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 2 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Label permutation, wrong-family exposure, matched replacement, focal exclusions and calibration checks probe the specificity of the gain.

**Updated Phrasly version:**

> Permuting labels, exposing to incorrect families, substituting equal numbers of other applications, removing focal families and recalibrating all models assesses the degree of specificity.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Permuting labels, exposing peers to other families, substituting equal numbers of other applications, removing focal families and checking calibration assess the degree of specificity.
~~~

**Corrections and rationale:** Clarified the controls and corrected agreement.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 014 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 30–30)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 3 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Cell-level contrasts distinguish repair of pooling losses, gains beyond repair and harmful exposure, alongside losses on other malware.

**Updated Phrasly version:**

> For each cell, the improvement can be partitioned into recovering poor performance due to pooling, additional improvement, degradation, and degradation for other families.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For each cell, the exposure effect can be partitioned into recovery of pooling losses, additional improvement and harmful exposure. Losses on other malware are assessed separately.
~~~

**Corrections and rationale:** Distinguished harmful exposure from the separate nonhidden outcome.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 015 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 31–31)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 4 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Exact peer doses and application-aligned representations reveal how response varies with family, client and feature space.

**Updated Phrasly version:**

> Varying the amount exposed by peers, and using features corresponding more closely to those available per application, characterises dependence on these factors.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Varying the exact peer dose and using application-aligned features characterise dependence on family, client and feature space.
~~~

**Corrections and rationale:** Restored exact dose and application alignment. Corrected subject agreement.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 016 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 32–33)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 5 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Worst-client outcomes, realized false positives and retrospective chronological comparisons test the limits of average gains.

**Updated Phrasly version:**

> Performance of the worst clients, actual FPRs and comparisons with chronologically earlier models indicate how far gains extend.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Performance of the worst clients, actual FPRs and retrospective chronological comparisons indicate how far gains extend.
~~~

**Corrections and rationale:** Chronology concerns retrospective splits, not model age.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 017 — Introduction › Contributions and Chapter Organization

**Source file:** `chapter/latex/sections/introduction.tex` (lines 35–35)

**Location:** Introduction › Contributions and Chapter Organization, paragraph 6 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The literature comparison motivates the framework. Study design and evaluation precede the results, their operational interpretation, limitations and directions for further research.

**Updated Phrasly version:**

> Relevant prior work is reviewed. Design and tests are then described, followed by results, discussion of their meaning in practice, caveats and suggested extensions.

**Status:** Completed

**Integration:** A — Accepted

**Final LaTeX span:**

~~~latex
Relevant prior work is reviewed. Design and tests are then described, followed by results, discussion of their meaning in practice, caveats and suggested extensions.
~~~

**Corrections and rationale:** None.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 018 — Background and Related Work

**Source file:** `chapter/latex/sections/related-work.tex` (lines 4–4)

**Location:** Background and Related Work, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The interpretation of peer exposure depends on what the detector observes, how clients share information and which threats are withheld during evaluation.

**Updated Phrasly version:**

> It will depend on the output of the detector, the degree to which information is shared with other clients, and the range of malware families excluded.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
The interpretation of peer exposure will depend on the inputs to the detector, the degree to which information is shared with other clients, and the range of malware families excluded.
~~~

**Corrections and rationale:** Restored the missing antecedent and detector inputs.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 019 — Background and Related Work › Android Representations, Labels, and Evaluation

**Source file:** `chapter/latex/sections/related-work.tex` (lines 8–8)

**Location:** Background and Related Work › Android Representations, Labels, and Evaluation, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Static analysis represents manifest permissions, components and code properties as a vector of attributes. Drebin uses sparse features and a linear classifier whose weights help explain individual classifications (Arp et al., 2014). Different families can share the same permissions. Even the set of available permissions changes over time, although Sabbah et al. (2026) found little performance difference when deprecated and restricted permissions were ignored. MaMaDroid models transitions between abstracted application programming interface (API) calls, allowing comparison as individual APIs change (Mariconti et al., 2017). M2FD combines static properties with dynamic observations from KronoDroid (Augello et al., 2025). These representations offer different opportunities for generalization. A family readily distinguished by call patterns may look much like benign applications under a permission-only representation, even after exposure.

**Updated Phrasly version:**

> Many approaches represent the app in terms of permissions, exported components, and other statically extractable features, typically as a binary vector. Drebin represents the app with a very large number of sparse binary features and trains a linear model, so the coefficients give some indication of why each app was classified as it was (Arp et al., 2014). Obvious problems include many families having identical permissions, and the range of permissions offered continuing to grow. However, omitting deprecated and no-longer-grantable permissions had minimal effect on results (Sabbah et al., 2026). Alternatively, MaMaDroid represents sequences of high-level abstractions over API calls invoked, which will be more robust to particular APIs being added or removed (Mariconti et al., 2017). M2FD uses a combination of static features and dynamic behaviour detected by KronoDroid (Augello et al., 2025). Each would allow different degrees of generalisation to unseen families; for example, a family with distinctive APIs might be difficult to distinguish from clean apps using permissions.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Many approaches represent the app in terms of permissions, exported components, and other statically extractable features, typically as a binary vector. Drebin represents the app with a very large number of sparse binary features and trains a linear model, so the coefficients give some indication of why each app was classified as it was \parencite{Arp2014}. Obvious problems include many families having identical permissions, and the range of permissions offered changing over time. However, \textcite{Sabbah2026} found that omitting deprecated and restricted permissions had minimal effect on results. Alternatively, MaMaDroid represents transitions between abstracted application programming interface (API) calls, allowing comparison as particular APIs are added or removed \parencite{Mariconti2017}. M2FD uses a combination of static features and dynamic behaviour from KronoDroid \parencite{Augello2025}. Each would allow different degrees of generalisation to unseen families; for example, a family with distinctive APIs might be difficult to distinguish from clean apps using permissions.
~~~

**Corrections and rationale:** Restored narrative citation, changing permissions and API transition model. Avoided guaranteed robustness.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 020 — Background and Related Work › Android Representations, Labels, and Evaluation

**Source file:** `chapter/latex/sections/related-work.tex` (lines 10–10)

**Location:** Background and Related Work › Android Representations, Labels, and Evaluation, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> AndroZoo metadata and LAMDA features and family labels support comparisons by market and period (Allix et al., 2016; Haque et al., 2026). However, corpus assembly and labeling rules influence malware prevalence. At a fixed FPR and recall, deployment precision depends on the prevalence in the deployment stream.

**Updated Phrasly version:**

> Data from AndroZoo, and the LAMDA features and ground truth, allow stratification over markets and times (Allix et al., 2016; Haque et al., 2026). The choice of apps included and criteria used to assign them to families will have a significant effect on the proportion of malware. For given values of FPR and TPR, precision at deployment would vary according to the proportion of malware seen.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Data from AndroZoo, and the LAMDA features and family labels, allow stratification over markets and times \parencite{Allix2016,Haque2026}. The choice of apps included and criteria used to assign them to families can affect the proportion of malware. For given values of FPR and recall, precision at deployment would vary according to the proportion of malware seen.
~~~

**Corrections and rationale:** Labels can be imperfect. No significance test was claimed.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 021 — Background and Related Work › Android Representations, Labels, and Evaluation

**Source file:** `chapter/latex/sections/related-work.tex` (lines 12–12)

**Location:** Background and Related Work › Android Representations, Labels, and Evaluation, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Family names can be synonyms, broad terms or labels at different levels of a hierarchy. AVClass2 maps antivirus vendors’ tags onto common categories (Sebastián & Caballero, 2020). A fixed mapping makes exclusions reproducible, but errors affect both training eligibility and membership of the test subgroup. CTK-Android uses family labels to define these groups while retaining malware status as the prediction target.

**Updated Phrasly version:**

> Many alternative and overlapping names have been used to describe each family, at varying degrees of generality. AVClass2 provides a mapping of most AVs' descriptions of families to a standard set of names (Sebastián & Caballero, 2020). Using a fixed mapping would allow consistent exclusion of unwanted families, but mis-mappings would affect which apps are trained on, as well as making up the evaluation group. For CTK-Android, families are only used to define groups of apps, all of which remain positive examples.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Many alternative and overlapping names have been used to describe each family, at varying degrees of generality. AVClass2 provides a mapping of antivirus vendors' tags to a standard set of names \parencite{Sebastian2020}. Using a fixed mapping would allow consistent exclusion of unwanted families, but mis-mappings would affect which apps are trained on, as well as which apps make up the evaluation group. For CTK-Android, families are only used to define groups of apps, while malware status remains the prediction target.
~~~

**Corrections and rationale:** Avoided assuming vendor coverage and preserved the binary prediction target.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 022 — Background and Related Work › Android Representations, Labels, and Evaluation

**Source file:** `chapter/latex/sections/related-work.tex` (lines 14–14)

**Location:** Background and Related Work › Android Representations, Labels, and Evaluation, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> TESSERACT shows how prevalence and temporal ordering affect measured performance (Pendlebury et al., 2019). Grouped holdouts address specified forms of identity overlap, whereas chronological holdouts test later cases. Neither automatically prevents leakage from future feature construction (Arp et al., 2022). Longitudinal, multimodal collections such as McNdroid (Kamol et al., 2026) also make it possible to compare representations on common applications, separating changes in feature space from changes in sample eligibility.

**Updated Phrasly version:**

> As described in TESSERACT, results vary substantially with the prevalence of each family, and with time (Pendlebury et al., 2019). Grouped holdout can remove various types of relatedness, and time-ordered holdout evaluates on subsequently released apps. Neither excludes the possibility of information about the holdout group influencing the features computed. Collections spanning a range of times and modalities, such as McNdroid (Kamol et al., 2026), allow different representations to be evaluated over identical sets of apps, removing variation due to the set of eligible apps.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
As described in TESSERACT, results vary substantially with the malware prevalence and temporal ordering \parencite{Pendlebury2019}. Grouped holdout can remove specified forms of identity overlap, and time-ordered holdout evaluates on later apps. Neither excludes the possibility of information about the holdout group influencing the features computed using future information \parencite{Arp2022}. Collections spanning a range of times and modalities, such as McNdroid \parencite{Kamol2026}, allow different representations to be evaluated over identical sets of apps, removing variation due to the set of eligible apps.
~~~

**Corrections and rationale:** Restored temporal ordering, identity scope and the future-feature leakage citation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 023 — Background and Related Work › Federated Learning Under Uneven Threat Coverage

**Source file:** `chapter/latex/sections/related-work.tex` (lines 18–18)

**Location:** Background and Related Work › Federated Learning Under Uneven Threat Coverage, paragraph 1 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Federated averaging (FedAvg) alternates local training and weighted averaging of model parameters (McMahan et al., 2017). Client updates depend on both the local distribution and the number of optimization steps. FedProx penalizes deviation from the current global parameters (T. Li et al., 2020). FedBN retains local batch-normalization parameters to accommodate feature shifts (X. Li et al., 2021). These approaches address heterogeneity without specifying which families are available to peers. FedBN serves here as a methodological precedent only.

**Updated Phrasly version:**

> With FedAvg, each client trains locally for some number of iterations, then the server averages all clients' models, weighted by some measure of the amount of local data (McMahan et al., 2017). The result sent to the server will therefore depend on local class prevalence and on the number of iterations. In FedProx, clients are penalised for moving too far away from the parameters received (T. Li et al., 2020). In FedBN, clients retain their own batch normalisation parameters, allowing variation in feature distributions (X. Li et al., 2021). None of these methods explicitly considers the range of families present at other clients. It has been used here simply as an example.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
With federated averaging (FedAvg), each client trains locally for some number of iterations, then the server averages all clients' models, weighted by some measure of the amount of local data \parencite{McMahan2017}. The result sent to the server will therefore depend on the local distribution and on the number of iterations. In FedProx, clients are penalised for moving too far away from the parameters received \parencite{Li2020}. In FedBN, clients retain their own batch normalisation parameters, allowing variation in feature distributions \parencite{Li2021}. None of these methods explicitly considers the range of families present at other clients. FedBN has been used here simply as an example.
~~~

**Corrections and rationale:** Expanded FedAvg and clarified local distributions and FedBN precedent.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 024 — Background and Related Work › Federated Learning Under Uneven Threat Coverage

**Source file:** `chapter/latex/sections/related-work.tex` (lines 20–20)

**Location:** Background and Related Work › Federated Learning Under Uneven Threat Coverage, paragraph 2 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> A client may have ample examples of both binary classes yet lack an entire malware family. Convergence alone does not guarantee good performance on rare outcomes (Shao et al., 2026). FedP3E shares perturbed class prototypes, providing indirect information on missing classes (Darwish et al., 2025). Withholding a subgroup within the malware class poses a different question because the detector can still learn from other positive examples.

**Updated Phrasly version:**

> A client could therefore have many samples from each class, but none from one or more families. As discussed above, good levels of convergence are no assurance of accurate classification of infrequent classes (Shao et al., 2026). The perturbed prototypes shared in FedP3E give some indication of the characteristics of unseen classes (Darwish et al., 2025). However, if only some sub-classes of malware are omitted, then the remaining samples should allow adequate learning.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
A client could therefore have many samples from each class, but none from one or more families. Good levels of convergence are no assurance of accurate classification of infrequent classes \parencite{Shao2026}. The perturbed prototypes shared in FedP3E give some indication of the characteristics of unseen classes \parencite{Darwish2025}. However, if only some sub-classes of malware are omitted, then the remaining samples still allow learning from other positive examples.
~~~

**Corrections and rationale:** Remaining positives permit learning without guaranteeing adequacy.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 025 — Background and Related Work › Federated Learning Under Uneven Threat Coverage

**Source file:** `chapter/latex/sections/related-work.tex` (lines 22–22)

**Location:** Background and Related Work › Federated Learning Under Uneven Threat Coverage, paragraph 3 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Android studies compare independent and identically distributed, heterogeneous and imbalanced client samples (Lee, 2023), combine statistical and graph features in FedHGCDroid (Jiang et al., 2022), and compare federated and centralized image classifiers under common splits (Ciaramella, Martinelli, Peluso, et al., 2026). Other comparisons examine image and token representations under family imbalance (Liu et al., 2026), similarity between visual explanations (Ciaramella, Martinelli, Santone, & Mercaldo, 2026), or robustness to noisy labels and malicious participants (Augello et al., 2026). LiM explicitly considers information disclosure and adversary assumptions (Gálvez et al., 2021). These evaluations address distinct properties of collaboration. Even a well-calibrated comparison of global and local accuracy leaves the contribution of relevant peer examples unresolved.

**Updated Phrasly version:**

> Various settings have been considered for Android data: i.i.d. versus non-i.i.d. and balanced versus imbalanced (Lee, 2023); combining statistics with graph-based features (Jiang et al., 2022); image-based models trained with federation or centrally using the same train and test partitions (Ciaramella, Martinelli, Peluso, et al., 2026); image- versus token-based representations when families are imbalanced (Liu et al., 2026); the degree of agreement of explanation maps generated for the same input (Ciaramella, Martinelli, Santone, and Mercaldo, 2026) and resilience to label noise and poisoning attacks by some clients (Augello et al., 2026). LiM allows various levels of information leakage to one or more adversaries (Gálvez et al., 2021). All of these compare some aspect of the effect of federation. None, however, determines how much benefit may be gained from other clients' samples of interest, even when overall accuracy is measured fairly.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Various settings have been considered for Android data: i.i.d. versus non-i.i.d. and balanced versus imbalanced \parencite{Lee2023}; combining statistics with graph-based features in FedHGCDroid \parencite{Jiang2022}; image-based models trained with federation or centrally using the same train and test partitions \parencite{Ciaramella2026}; image- versus token-based representations when families are imbalanced \parencite{Liu2026}; the degree of agreement of explanation maps generated for the same input \parencite{Ciaramella2026b} and resilience to label noise and poisoning attacks by some clients \parencite{Augello2026}. LiM examines information disclosure and adversary assumptions \parencite{Galvez2021}. All of these compare some aspect of the effect of federation. Overall accuracy alone, however, does not determine how much benefit may be gained from other clients' samples of interest, even when overall accuracy is measured fairly.
~~~

**Corrections and rationale:** Restored FedHGCDroid and LiM threat assumptions. Kept original APA keys.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 026 — Background and Related Work › Temporal Drift and Adaptation

**Source file:** `chapter/latex/sections/related-work.tex` (lines 26–26)

**Location:** Background and Related Work › Temporal Drift and Adaptation, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> M2FD compares initial, periodic and drift-triggered training on successive time slices (Augello et al., 2025, Sections 4–5). FL-MalDrift varies drift timing and magnitude across clients (Patel, Tomar, Pateriya, & Haripriya, 2026), while FL-CL-IDS addresses forgetting and communication costs through adaptive local regularization and selective uploads (Khreasat & Villarrubia González, 2026). Using collection eras as clients also allows comparison with centralized and sequential learning under equivalent data availability (Patel, Tomar, Pateriya, & Beg, 2026). Adaptation studies ask when and how to update a detector. A chronological exposure comparison asks whether relevant examples in earlier peer data help detect later applications under a given training schedule.

**Updated Phrasly version:**

> M2FD trains at the start, at regular intervals, and when drift is detected, each time over a subsequent period (Augello et al., 2025, §4 and §5). In FL-MalDrift, drift occurs at different times and to a varying degree for each client (Patel, Tomar, Pateriya, and Haripriya, 2026). FL-CL-IDS seeks to limit catastrophic forgetting and the amount of data sent to the server (Khreasat and Villarrubia González, 2026). Treating each era as a separate client permits comparison against centralised training and against training sequentially over all eras, in each case with access to the same total amount of data (Patel, Tomar, Pateriya, and Beg, 2026). These all consider the frequency and circumstances of re-training. Here we wish to know if training on other clients' earlier samples of interest would improve detection of subsequent instances.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
M2FD compares initial, periodic and drift-triggered training on successive time slices \parencite[Sections~4--5]{Augello2025}. In FL-MalDrift, drift occurs at different times and to a varying degree for each client \parencite{Patel2026}. FL-CL-IDS seeks to limit catastrophic forgetting and the amount of data sent to the server through adaptive local regularization and selective uploads \parencite{Khreasat2026}. Treating each era as a separate client permits comparison against centralised training and against training sequentially over all eras, in each case with access to the same total amount of data \parencite{Patel2026b}. These all consider the frequency and circumstances of re-training. The question here is whether training on other clients' earlier samples of interest would improve detection of subsequent instances under a given training schedule.
~~~

**Corrections and rationale:** Removed authorial voice and restored update mechanisms and fixed schedule.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 027 — Background and Related Work › Comparing Exposure Designs

**Source file:** `chapter/latex/sections/related-work.tex` (lines 30–30)

**Location:** Background and Related Work › Comparing Exposure Designs, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> CELEST provides a direct precedent for studying threats observed by a peer but absent from local training (Ongun et al., 2025). Two university networks trained on different types of malicious traffic and evaluated the other’s assigned threats. Each network used 80% of its assigned traffic for training and 20% for testing. The study reports local and federated precision–recall performance and the global model’s FPR at 90% recall. The focal type remained available at one peer, so the federated comparison combines exposure with training on other participants’ data.

**Updated Phrasly version:**

> In CELEST, each site was required to detect some threats for which it did not have training data, but which were represented at the other site (Ongun et al., 2025). There were 2 sites (universities), each with 2 categories of attack. 80% of each category was used for training the respective site and 20% to test it. Precision-recall curves were obtained for the local and federated models, and the FPR of the global model when achieving 90% recall. Since one site always had examples of the focus category, this measures the benefit of federation in addition to seeing examples at another site.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
In CELEST, each site was required to detect some threats for which it did not have training data, but which were represented at the other site \parencite{Ongun2025}. Two university networks trained on different types of malicious traffic and evaluated the other's assigned threats. Each network used 80\% of its assigned traffic for training and 20\% for testing. Precision--recall curves were obtained for the local and federated models, and the FPR of the global model when achieving 90\% recall. Since one site always had examples of the focus category, the federated comparison combines exposure with training on other participants' data.
~~~

**Corrections and rationale:** Removed unsupported category count and restored the assigned traffic split and combined comparison.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 028 — Background and Related Work › Comparing Exposure Designs

**Source file:** `chapter/latex/sections/related-work.tex` (lines 32–32)

**Location:** Background and Related Work › Comparing Exposure Designs, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> CyberForce varies the fraction of Internet of Things (IoT) agents missing an attack, up to omission by all agents (Feng et al., 2025). It evaluates correct mitigation actions and examines exposure to related attacks. This all-agent absence condition is a substantive precedent for federation-wide omission. Table 1 compares the interventions and endpoints. A correct mitigation action and a detection at a fixed recall target each answer a different operational question from the one faced by a client whose benign alert budget constrains the threshold. In the latter setting, the fraction of locally missing malware detected at that threshold is itself the outcome of interest.

**Updated Phrasly version:**

> CyberForce omits an attack from between some and all of the IoT agents, and records the proportion correctly mitigated and the vulnerability to associated attacks (Feng et al., 2025). Thus it satisfies the stronger requirement of omission from all agents. Table 1 summarizes the omissions and outcomes. Both correct mitigation and detection with recall constrained to a given value are natural measures for other applications. Neither applies directly where a maximum acceptable number or proportion of false positives determines the decision threshold, and so detection of the proportion of malware absent locally, at this threshold, is the relevant measure.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
CyberForce omits an attack from some or all of the Internet of Things (IoT) agents, and records the proportion correctly mitigated and exposure to related attacks \parencite{Feng2025}. Thus it satisfies the stronger requirement of omission from all agents. Table~\ref{tab:related-work} summarizes the omissions and outcomes. Both correct mitigation and detection with recall constrained to a given value are natural measures for other applications. Neither applies directly where a maximum acceptable number or proportion of false positives determines the decision threshold, and so the proportion of locally absent malware detected at this threshold is the relevant measure.
~~~

**Corrections and rationale:** Restored IoT expansion, related exposure and table link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 029 — Background and Related Work › Comparing Exposure Designs

**Source file:** `chapter/latex/sections/related-work.tex` (lines 77–77)

**Location:** Background and Related Work › Comparing Exposure Designs, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Leave-one-family-out evaluation tests recognition of unseen malware families (Ishfaq et al., 2026). IoT studies also withhold botnet attacks from selected devices while retaining them elsewhere (Popoola et al., 2022). A paired peer-present arm asks how recognition of the same subgroup changes when peers can train on it.

**Updated Phrasly version:**

> Withholding all members of one or more families is a natural way to measure detection of novel families (Ishfaq et al., 2026). Several works on IoT omit some botnets from a subset of machines but include them on others (Popoola et al., 2022), with a corresponding set of machines where all peers include the botnets.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Withholding all members of one or more families is a natural way to measure detection of unseen families \parencite{Ishfaq2026}. IoT studies omit some botnets from a subset of machines but include them on others \parencite{Popoola2022}. A paired peer-present arm asks how recognition of the same subgroup changes when peers can train on it.
~~~

**Corrections and rationale:** Avoided global novelty and restored the paired comparison in place of an unsupported all-peer condition.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 030 — Background and Related Work › Comparing Exposure Designs

**Source file:** `chapter/latex/sections/related-work.tex` (lines 34–75; approximate match: passage contains math, a float note or a partial paragraph)

**Location:** Background and Related Work › Comparing Exposure Designs, Table 1 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> The comparison refers to the authors’ full-text manuscripts (CELEST, Section IV-B and Table III; CyberForce, Section V-B, Tables IX–X, and Figures 4–5). PR-AUC is the area under the precision–recall curve. FPR is the false-positive rate. Mitigation-action accuracy is a policy endpoint for which a calibrated binary screen is inapplicable.

**Updated Phrasly version:**

> These details were taken from the published papers: CELEST, Section IV-B, Table III; CyberForce, Section V-B, Tables IX and X and Figures 4 and 5. PR-AUC denotes the area under the precision-recall curve; FPR, the false positive rate. As discussed above, accuracy of mitigation action is not meaningfully summarized by PR-AUC or similar measures based on a thresholded probability.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
These details were taken from the authors' full-text manuscripts: CELEST, Section~IV-B, Table~III; CyberForce, Section~V-B, Tables~IX--X and Figures~4--5. PR-AUC denotes the area under the precision--recall curve; FPR, the false positive rate. Mitigation-action accuracy is a policy endpoint for which a calibrated binary screen is inapplicable.
~~~

**Corrections and rationale:** Preserved manuscript locators and the policy endpoint distinction.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 031 — Background and Related Work › Comparing Exposure Designs

**Source file:** `chapter/latex/sections/related-work.tex` (lines 79–79)

**Location:** Background and Related Work › Comparing Exposure Designs, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Together these designs establish the importance of local absence, peer availability and residual detection under global absence. The unresolved question for binary Android screening is how much recall changes when peers gain access to a selected family under fixed client budgets, how much of that increment repairs a loss relative to local training, and what happens to detection elsewhere.

**Updated Phrasly version:**

> Hence there is clear motivation to measure the effect of omission locally, from peers, and from all. For Android malware it remains to determine the increase in recall achievable if peers include examples of nominated families, subject to fixed thresholds on clients, how much of this offsets the decrease from omitting them locally, and the consequent effect on detection of other malware.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Hence there is clear motivation to measure the effect of omission locally, from peers, and from all. For Android malware it remains to determine the change in recall if peers include examples of nominated families, subject to fixed client training budgets, how much of this offsets a loss relative to local training, and the consequent effect on detection of other malware.
~~~

**Corrections and rationale:** Budgets are fixed. Repair is measured relative to local training.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 032 — Complementary Threat Knowledge Framework

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 4–4)

**Location:** Complementary Threat Knowledge Framework, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Suppose a local detector recognizes 50% of a withheld family’s test cases. On those same cases, collaboration reaches 55% with the family absent everywhere and 65% with examples at peers. Residual pooling contributes 5 percentage points (pp) and complementary exposure 10 pp to the 15 pp total gain. A target can have several such families. In this example, comparison with local training alone would credit the entire 15 pp to collaboration without revealing whether the model could already recognize the family from other threats.

**Updated Phrasly version:**

> For illustration, assume 50% of test instances from a nominated family are detected locally. If the family is omitted throughout, the corresponding figure with collaboration is 55%, increasing to 65% if included at peers. Detection of instances remaining undetected locally therefore accounts for 5pp of the overall improvement of 15pp, with the balance due to other families included at peers. There may of course be more than one nominated family. Measured against local training only, all 15pp would be attributed to collaboration, masking any ability to detect instances of this family based on other families.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
For illustration, assume 50\% of test instances from a locally withheld family are detected locally. If the family is omitted throughout, the corresponding figure with collaboration is 55\%, increasing to 65\% if included at peers. Residual pooling contributes 5 percentage points (pp) and complementary exposure 10 pp to the 15 pp total gain. There may of course be more than one nominated family. Measured against local training only, all 15 pp would be attributed to collaboration, masking any ability to detect instances of this family based on other families.
~~~

**Corrections and rationale:** Restored the 5 and 10 point split and withheld-family condition.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 033 — Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 8–8)

**Location:** Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Let $\mathcal C$ denote the client domains and $\mathcal H_{s,c}$ the families assigned to target $c \in \mathcal C$ in run $s$. All other participating clients are peers for those families. A client can be a target for some families and a peer for others. In the controlled design, locally unseen refers to absence from the target's sampled training rows, even when examples exist elsewhere in the corpus.

**Updated Phrasly version:**

> Let $\mathcal C$ be the set of clients and $\mathcal H_{s,c}$ nominated families for target $c$, where $c \in \mathcal C$ and $s$ indexes the run. All other clients would be peers with respect to these families. Trivially, any one client may be target for some families and peer with respect to others. 'Absent locally' means omitted from the rows chosen to train the target model, although they may be included for other clients.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Let \(\mathcal C\) be the set of client domains and \(\mathcal H_{s,c}\) the set of nominated families for target \(c\), where \(c \in \mathcal C\) and \(s\) indexes the run. All other participating clients would be peers with respect to these families. Trivially, any one client may be target for some families and peer with respect to others. Locally unseen means omitted from the rows chosen to train the target model, although they may be included for other clients.
~~~

**Corrections and rationale:** Specified participating domains and assignment set. Preserved mathematical delimiters.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 034 — Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 10–10)

**Location:** Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Table 2 distinguishes training eligibility from the choice of learner. Each arm uses the relevant client’s benign calibration rows to set its own threshold.

**Updated Phrasly version:**

> Table 2 refers only to which clients may be trained, not to which is the learner. All arms would use rows from their corresponding client to determine an appropriate cut-off.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Table~\ref{tab:exposure-arms} refers to training eligibility, independently of the choice of learner. All arms would use benign calibration rows from their corresponding client to determine an appropriate cut-off.
~~~

**Corrections and rationale:** Eligibility applies to training examples. Restored benign client calibration and table link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 035 — Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 28–28)

**Location:** Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Figure 1 illustrates a single assignment with identical target samples in both collaborative comparison arms.

**Updated Phrasly version:**

> All targets would receive the same test applications in the two arms compared in Figure 1.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For a single assignment, the target would have the same training sample in the two arms compared in Figure~\ref{fig:exposure}.
~~~

**Corrections and rationale:** The illustration fixes a single target sample, not all targets.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 036 — Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 30–36)

**Location:** Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions, Figure 1 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Symbols and counts are illustrative. Eligible rows fill vacated slots. Peer B contributes without selected-family examples. Full exposure lifts exclusions for the learner being evaluated.

**Updated Phrasly version:**

> The letters and numbers shown should of course be interpreted generically. Any number of eligible rows may be used to replace excluded rows. Peer B would provide rows from all other families. Removing all exclusions applies if the learner is the target.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
The letters and numbers shown should of course be interpreted generically. Eligible rows fill vacated slots. Peer B contributes without selected-family examples. Full exposure lifts exclusions for the learner being evaluated.
~~~

**Corrections and rationale:** Restored fixed replacement slots, Peer B and learner-specific full exposure.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 037 — Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 38–38)

**Location:** Complementary Threat Knowledge Framework › Targets, Peers, and Exposure Conditions, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> With multiple assignments, even a target’s sample can change between arms when it supplies another family’s examples as a peer. Replacements may change class and family composition. The matched-replacement and focal-family analyses in Experimental Results examine this sensitivity.

**Updated Phrasly version:**

> If there is more than one assignment, the set of samples for some target may therefore differ between arms, if that target provides peer rows for another. Such replacements could introduce new classes or families. Both the matched replacement analysis and the restriction to assigned families (see Experimental Results) address this issue.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
If there is more than one assignment, the set of samples for some target may therefore differ between arms, if that target provides peer rows for another. Such replacements could change class and family composition. Both the matched replacement analysis and the focal-family analysis (see Section~\ref{sec:results}) address this issue.
~~~

**Corrections and rationale:** Restored composition changes, focal analysis and results link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 038 — Complementary Threat Knowledge Framework › Recall Contrasts

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 42–58; approximate match: passage contains math, a float note or a partial paragraph)

**Location:** Complementary Threat Knowledge Framework › Recall Contrasts, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> For target $c$ in run $s$, $T_{s,c}^{g}$ contains the test cases from families in $\mathcal H_{s,c}$ within scope $g$, either the target's own domain or all domains federation-wide. Let $z_{a,s,c}(x)$ denote arm $a$'s score for application $x$ and $\tau_{a,s,c}(\alpha)$ its threshold at nominal FPR $\alpha$. For a nonempty set, the indicator counts a detection only above threshold, giving recall

**Updated Phrasly version:**

> Let $T_{s,c}^{g}$ be all test applications belonging to any family in $\mathcal H_{s,c}$, where $g$ denotes restriction to the target's own domains, or otherwise all clients. Let $z_{a,s,c}(x)$ be the score returned by arm $a$ for application $x$, and $\tau_{a,s,c}(\alpha)$ the cut-off corresponding to an FPR of $\alpha$. Then, provided the set of applications is non-empty, the following gives the proportion detected:

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For target \(c\) in run \(s\), let \(T_{s,c}^{g}\) be all test applications belonging to any family in \(\mathcal H_{s,c}\), where \(g\) denotes restriction to the target's own domain or inclusion of all domains federation-wide. Let \(z_{a,s,c}(x)\) be the score returned by arm \(a\) for application \(x\), and \(\tau_{a,s,c}(\alpha)\) the cut-off corresponding to a nominal FPR of \(\alpha\). Then, provided the set of applications is non-empty, the following gives the proportion detected strictly above the cut-off:
~~~

**Corrections and rationale:** Restored target and run, scope, nominal threshold and strict inequality.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 039 — Complementary Threat Knowledge Framework › Recall Contrasts

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 42–58; approximate match: passage contains math, a float note or a partial paragraph)

**Location:** Complementary Threat Knowledge Framework › Recall Contrasts, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The client-macro recall $R_{a,s}^{g}(\alpha)$ averages $r_{a,s,c}^{g}(\alpha)$ equally over supported targets. The main federation-wide endpoint requires a nonempty set and the own-domain endpoint at least 15 assigned-family test rows per target. The same targets contribute across paired arms. At fixed scope and nominal FPR, write these means as $L_s$ for local training, $A_{m,s}$ for learner $m$ under joint absence and $P_{m,s}$ for peer presence. The arm index thus specifies the learner as well as the exposure condition. The paired contrasts are

**Updated Phrasly version:**

> Averaging $r_{a,s,c}^{g}(\alpha)$ over all targets with at least one application gives the client-macro average recall $R_{a,s}^{g}(\alpha)$. For the primary endpoints, the set of all applications must be non-empty, and there must be at least 15 test applications from assigned families for $g$ equal to the target's own domain. The set of targets will be the same for each pair of arms. For a given value of $g$ and nominal FPR $\alpha$, denote the averages by $L_s$, $A_{m,s}$ and $P_{m,s}$ for local, joint absence of learner $m$, and peer rows from $m$, respectively. It is convenient to let the subscript $a$ denote both the learner and whether or not there are peer rows. We are interested in the differences

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Averaging \(r_{a,s,c}^{g}(\alpha)\) equally over supported targets gives the client-macro average recall \(R_{a,s}^{g}(\alpha)\). The main federation-wide endpoint requires a nonempty set and the own-domain endpoint at least 15 assigned-family test rows per target. The set of targets will be the same for each pair of arms. For a given value of \(g\) and nominal FPR \(\alpha\), denote the averages by \(L_s\), \(A_{m,s}\) and \(P_{m,s}\) for local training, joint absence for learner \(m\), and peer presence for the same learner, respectively. It is convenient to let the subscript \(a\) denote both the learner and the exposure condition. The paired contrasts are
~~~

**Corrections and rationale:** Restored equal weighting, per-target support and exposure arms for learner m. Removed authorial voice.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 040 — Complementary Threat Knowledge Framework › Recall Contrasts

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 42–58; approximate match: passage contains math, a float note or a partial paragraph)

**Location:** Complementary Threat Knowledge Framework › Recall Contrasts, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Multiplying each difference of proportions by 100 gives percentage points, averaged over paired seeds. Full exposure gives a learner-specific empirical reference $F_{m,s}$, without imposing an upper bound. The archived headroom statistic uses centralized full exposure minus local recall. For comparison with the primary FedAvg arms, the full-exposure learner is also FedAvg. Even with exclusions lifted, finite sampling can leave a particular client without examples of an eligible family.

**Updated Phrasly version:**

> for all pairs of arms, multiplied by 100 to give percentage points, and averaged over all random seeds. As before, there is no maximum imposed on $F_{m,s}$, the full-exposure recall achievable by learner $m$. The stored value of headroom is based on the difference between centralized full exposure and local. Note that the learner would be trained by FedAvg in this case. Some eligible families may nevertheless be absent from a given client's data.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Each difference of proportions is multiplied by 100 to give percentage points, and averaged over paired seeds. Full exposure gives a learner-specific empirical reference \(F_{m,s}\), without imposing an upper bound. The stored value of headroom is based on the difference between centralized full exposure and local recall. For comparison with the primary FedAvg arms, the full-exposure learner is also FedAvg. Some eligible families may nevertheless be absent from a given client's sample due to finite sampling.
~~~

**Corrections and rationale:** Restored paired seeds, empirical reference and distinction between centralized headroom and FedAvg comparisons.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 041 — Complementary Threat Knowledge Framework › Recall Contrasts

**Source file:** `chapter/latex/sections/ctk-framework.tex` (lines 60–60)

**Location:** Complementary Threat Knowledge Framework › Recall Contrasts, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Pooling captures changes in data, fitting and calibration under collaboration without assigned-family examples. Equation 2 captures the incremental contrast under the exposure intervention, including consequent changes in replacement rows, fitted scores and thresholds.

**Updated Phrasly version:**

> This pooling together reflects the combined effect on available data, fitted model and cut-off. Equation 2 gives the total effect of allowing peer rows from the learner, and hence also any effect on replacement rows, scores and cut-off.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
This pooling under joint absence reflects the combined effect on available data, fitted model and cut-off. Equation~\ref{eq:ctk} gives the incremental contrast for allowing assigned-family rows at peers, and hence also any effect on replacement rows, scores and cut-off.
~~~

**Corrections and rationale:** Separated residual pooling from the incremental exposure contrast and restored equation link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 042 — Datasets and Controlled-Exposure Study Design

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 4–4)

**Location:** Datasets and Controlled-Exposure Study Design, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Figure 2 traces how application identities and market histories define four clients with separate fit, calibration and test roles.

**Updated Phrasly version:**

> Figure 2 shows an example of the different applications available to each of 4 clients for training, calibration and testing.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Figure~\ref{fig:cohort} shows how application identities and market histories define four clients with separate roles for training, calibration and testing.
~~~

**Corrections and rationale:** Restored cohort construction and figure link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 043 — Datasets and Controlled-Exposure Study Design › Corpus and Client Construction

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 8–8)

**Location:** Datasets and Controlled-Exposure Study Design › Corpus and Client Construction, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The primary LAMDA release (Haque et al., 2026) contains 1,008,381 applications (369,906 malicious and 638,475 benign). Checks confirmed unique SHA-256 identifiers, 925 manifest and disassembly features, and the supplied VirusTotal rules of at least four detections for malware and none for benign applications. Nonzero features were binarized. All identifiers joined to AndroZoo (Allix et al., 2016) for package and market metadata. Detection counts agreed across these related sources.

**Updated Phrasly version:**

> The main version of LAMDA (Haque et al., 2026) comprises 1,008,381 applications: 369,906 malware and 638,475 benign. All had distinct SHA-256 hashes, 925 manifest and disassembly fields, and met the respective minimum number of VirusTotal positives supplied with the data (4 or more, and 0). All non-zero values were binarised. All applications could be linked to records in AndroZoo (Allix et al., 2016) to obtain further information about their package and markets. As expected, the numbers of positives on VirusTotal were consistent.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
The main version of LAMDA \parencite{Haque2026} comprises 1,008,381 applications: 369,906 malware and 638,475 benign. All had distinct SHA-256 hashes, 925 manifest and disassembly fields, and met the supplied VirusTotal criteria (4 or more detections for malware and none for benign applications). All non-zero values were binarised. All applications could be linked to records in AndroZoo \parencite{Allix2016} to obtain further information about their package and markets. As expected, the numbers of positives on VirusTotal were consistent.
~~~

**Corrections and rationale:** Zero detections is an exact requirement for benign apps.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 044 — Datasets and Controlled-Exposure Study Design › Corpus and Client Construction

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 10–10)

**Location:** Datasets and Controlled-Exposure Study Design › Corpus and Client Construction, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Restricting each application to a single selected market excluded 72,592 multiple-market and 103,624 other-market rows. Anzhi and AppChina provide malware-heavy domains. Splitting Google Play before June 2019 (Play early) and from June 2019 inclusive (Play late) introduces within-market variation. Table 3 shows how sharply malware prevalence differs even between these two predominantly benign domains, affecting the balance of missed detections and false alarms.

**Updated Phrasly version:**

> Only one market per application was retained, removing 72,592 applications appearing on more than one market and 103,624 on some other market. As noted above, both Anzhi and AppChina contain relatively large numbers of malware. Furthermore, it seemed reasonable to distinguish Google Play listed before versus on and after June 2019 (Play early versus Play late). There is therefore considerable variation of the proportion of malware within markets, as apparent from Table 3, which will affect the trade-off between false negatives and false positives.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Only applications with a single selected market were retained, removing 72,592 applications appearing on more than one market and 103,624 on some other market. Both Anzhi and AppChina contain relatively large proportions of malware. Furthermore, Google Play applications were split into those listed before versus on and after June 2019 (Play early versus Play late). There is therefore considerable variation of the proportion of malware between these two predominantly benign Google Play domains, as apparent from Table~\ref{tab:dataset}, which will affect the trade-off between false negatives and false positives.
~~~

**Corrections and rationale:** Clarified single-market eligibility, period split and scope of prevalence variation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 045 — Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 41–41)

**Location:** Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The transitive closure of shared package names or exact 925-bit vectors yielded 408,134 identity components among 832,165 applications. Each component occupied one role, even across domains. Identical vectors within the test role still contribute individual rows.

**Updated Phrasly version:**

> There were 408,134 connected components after linking all applications with a common package name or identical vector of all 925 values, out of 832,165 total applications. As before, each connected component was assigned to only one role overall. However, there could of course be several rows with identical values in, for example, the test set.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
There were 408,134 connected components after linking all applications with a common package name or identical vector of all 925 values, out of 832,165 total applications. Each connected component was assigned to only one role overall. However, identical vectors in the test set still contributed individual rows.
~~~

**Corrections and rationale:** Specified that identical test vectors retain individual rows.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 046 — Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 43–43)

**Location:** Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Each seed randomly ordered components. The cumulative position of each component’s first row determined its role against 60% fit, 20% calibration and 20% test targets. Of 16 candidates, the partition maximizing the sum of eligible controlled and natural-scarcity target–family pair counts was retained, with ties resolved by earliest generation. Selection used fit and test support, never prediction scores. This favors well-supported assignments. Across primary seeds, counts ranged from 499,299 to 499,310 fit, 166,423 to 166,464 calibration and 166,402 to 166,433 test rows. Checks varied partition salts (deterministic inputs to randomization), grouped by package alone or accepted the first candidate without searching.

**Updated Phrasly version:**

> For each seed, components were randomly permuted. Components were allocated in turn, according to the cumulative number of rows up to and including the first row of the component, to achieve the desired proportions of 60% fit, 20% calibration and 20% test. The best of 16 possible partitions, that is, greatest total number of target and controlled target families represented, was chosen (or the first such, if several). It was thus based on the number of rows in fit and test only. Hence there would be a bias towards families with substantial representation. For the various main seeds, the numbers of rows were 499,299 to 499,310 fit, 166,423 to 166,464 calibration and 166,402 to 166,433 test. Also tried were varying the salt, linking only on common package name, and taking the first of the 16 partitions.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For each seed, components were randomly permuted. Components were allocated in turn, according to the cumulative number of rows up to and including the first row of the component, targeting proportions of 60\% fit, 20\% calibration and 20\% test. The best of 16 possible partitions, that is, the one maximizing the sum of eligible controlled and natural-scarcity target--family pair counts, was chosen (or the first such, if several). It was thus based on fit and test support, never prediction scores. Hence there would be a bias towards families with substantial representation. For the various main seeds, the numbers of rows were 499,299 to 499,310 fit, 166,423 to 166,464 calibration and 166,402 to 166,433 test. Also tried were varying the partition salt (a deterministic input to randomization), linking only on common package name, and taking the first of the 16 partitions.
~~~

**Corrections and rationale:** Restored candidate criterion, score exclusion and salt definition.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 047 — Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 31–37)

**Location:** Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility, Figure 2 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Source linkage uses SHA-256. The displayed percentages are split targets. Eligibility screening and exposure assignment follow component assignment to roles.

**Updated Phrasly version:**

> All linking back to source data was done using SHA-256. Figures given are proportions of rows allocated to each target. Eligible targets and exposures were then assigned.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All linking back to source data was done using SHA-256. Figures given are target proportions for each split. Eligibility screening and exposure assignment followed component assignment to roles.
~~~

**Corrections and rationale:** Distinguished split targets from realized proportions and restored assignment order.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 048 — Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 45–45)

**Location:** Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> LAMDA supplies VirusTotal family mappings based on AVClass2 (Haque et al., 2026; Sebastián & Caballero, 2020). Of the retained malware rows, 144,295 (56.02%) had one of 861 eligible named labels, 110,584 (42.93%) were singletons and 2,685 (1.04%) unknown. The last two groups remain available for binary detection but cannot define exposures. Coverage gives no estimate of label accuracy.

**Updated Phrasly version:**

> As described earlier, malware are assigned families from VirusTotal using AVClass2 (Haque et al., 2026; Sebastián and Caballero, 2020). 144,295 (56.02%) of the retained malware were assigned an eligible family, from 861 possible values; 110,584 (42.93%) were a singleton value and 2,685 (1.04%) had an unknown value. These would all be retained for the task of detecting the presence of malware, but not used to define exposures. Nothing can be inferred about the correctness of assigned families.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
LAMDA supplies VirusTotal family mappings based on AVClass2 \parencite{Haque2026,Sebastian2020}. 144,295 (56.02\%) of the retained malware were assigned an eligible family, from 861 possible values; 110,584 (42.93\%) were a singleton value and 2,685 (1.04\%) had an unknown value. The last two groups would be retained for the task of detecting the presence of malware, but not used to define exposures. Coverage alone gives no estimate of the correctness of assigned families.
~~~

**Corrections and rationale:** Restricted exposure exclusion to singleton and unknown labels.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 049 — Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 47–47)

**Location:** Datasets and Controlled-Exposure Study Design › Identity Groups, Partitions, and Target Eligibility, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Families with at least 600 rows across at least two domains were ranked by descending support, breaking ties alphabetically. Alternating ranks supplied eight primary and eight replication candidates. Controlled eligibility required at least 20 target fit rows, 150 fit rows across peers, 50 federation-wide test rows and 500 remaining target fit rows after exclusion. Assignment proceeded in family order using seeded permutations of feasible targets and tracking remaining capacity. Seven families qualified per primary seed. All 1,921 frmy rows belonged to one identity component, precluding simultaneous fit and test support. The expanded study separately screened named families for controlled eligibility on a reference split, interleaved 32 ranked families across four batches and reassessed support per seed. The reference split used seed and salt zero. A family could consequently enter the expanded analysis even if it was outside the original candidate lists, and support could vary across subsequent splits.

**Updated Phrasly version:**

> All families with 600 or more rows in 2 or more domains were ordered by decreasing support, with ties broken by alphabetical order. Alternate positions in this list provided 8 families each for primary and replication. In addition, to be eligible for controlled studies, families were required to have at least 20 target fit rows, 150 or more rows fitting other members of the family, 50 rows testing other members of the family and 500 or more target fit rows left, after any exclusions. Families were considered in turn, with targets randomly ordered (using an appropriate seed) and the number of available rows for each kept under review. For all 7 seeds there were 7 eligible families. All rows (1,921) for frmy lay within a single identity group, so no family could satisfy both fit and test criteria. Families nominated for the extended study were therefore all tested for controlled-study eligibility against a further "reference" split, and the top 32 ranked families divided among 4 sets. Support would of course be recalculated for each new split. The reference split corresponded to seed = 0 and salt = 0. It was therefore possible for other families to be included in the extended study, and for levels of support to change.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All families with 600 or more rows across 2 or more domains were ordered by decreasing support, with ties broken by alphabetical order. Alternate positions in this list provided 8 families each for primary and replication. In addition, to be eligible for controlled studies, families were required to have at least 20 target fit rows, 150 or more fit rows across peers, 50 federation-wide test rows and 500 or more target fit rows left, after any exclusions. Families were considered in turn, with feasible targets randomly ordered (using an appropriate seed) and the number of available rows for each kept under review. For each primary seed there were 7 eligible families. All rows (1,921) for frmy lay within a single identity group, so frmy could satisfy both fit and test criteria. Named families for the extended study were separately tested for controlled-study eligibility against a further reference split, and the 32 ranked families interleaved across 4 sets. Support would of course be recalculated for each new split. The reference split corresponded to seed = 0 and salt = 0. It was therefore possible for other families to be included in the extended study, and for levels of support to change.
~~~

**Corrections and rationale:** Restored peer and test populations, seven families per seed, frmy-specific failure and interleaved expansion.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 050 — Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 51–51)

**Location:** Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions, paragraph 1 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Each client took the first 6,000 eligible rows without replacement from a seeded fit order (1,500 in the reduced-budget sensitivity). All primary arms filled their budgets. Each assigned family had to occur at least once across sampled peers, distinct from the 150-row pool requirement. Natural scarcity required a target share of at most 5% of family fit rows, at least 150 peer fit rows and 15 own-domain test rows. Target examples remained eligible under peer presence but were excluded under joint absence.

**Updated Phrasly version:**

> For each client, up to the first 6,000 available rows were selected, without replacement, according to a seeded random ordering of all fit rows (up to 1,500, as described under Reduced budget). There were sufficient rows to fill all budgets. As well as having 150 or more rows fitting other family members overall, each family assigned to any client had to be represented in the sample of at least one other peer. To satisfy the naturally rare criterion, the target would comprise no more than 5% of all rows fitting the family, there would need to be 150 or more rows fitting other family members, and 15 or more rows testing the target's own domain. As before, target rows would be retained if any other family member was represented, and removed only if all family members were absent.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
For each client, the first 6,000 eligible rows were selected, without replacement, according to a seeded random ordering of all fit rows (1,500 in the reduced-budget sensitivity). All primary budgets were filled. As well as having 150 or more fit rows across peers, each family assigned to any client had to be represented in the sample of at least one other peer. To satisfy the naturally rare criterion, the target would comprise no more than 5\% of all fit rows for the family. There would need to be 150 or more peer fit rows, and 15 or more own-domain test rows. Target examples remained eligible under peer presence but were excluded under joint absence.
~~~

**Corrections and rationale:** Restored required budgets, peer support versus realized exposure and natural-scarcity eligibility. Confirmed realized budget use. Clarified the fit denominator and sentence boundary.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 051 — Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 53–53)

**Location:** Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions, paragraph 2 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Permutation shuffled eligible family labels while preserving their counts and binary labels. The wrong-family placebo substituted other families into peers’ absence samples, reallocating unsupported substitutions across eligible peers. For each target, the placebo sought a distinct unassigned named family with at least 400 corpus malware rows, matching peer fit support as closely as the available unused examples allowed. Consequently, the placebo need not reproduce the original distribution of exposure across individual peers.

**Updated Phrasly version:**

> Eligible rows were randomly permuted within family and binary label. For the wrong-family control, rows from other families were inserted in the joint absence samples of each peer, with as even a spread over eligible peers as possible. Within each target, an attempt was made to select an unassigned nominated family with 400 or more known instances of malware in the corpus, with as close an approximation as possible to the number of rows fitting each relevant peer. It should be emphasized, however, that there was no requirement that the number of rows from each peer be similar to the original.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Permutation shuffled eligible family labels while preserving their counts and binary labels. For the wrong-family control, rows from other families were substituted into peers' joint absence samples, reallocating unsupported substitutions across eligible peers. Within each target, an attempt was made to select a distinct unassigned named family with 400 or more known instances of malware in the corpus, with as close an approximation as possible to peer fit support given the available unused examples. It should be emphasized, however, that there was no requirement that the number of rows from each peer be similar to the original.
~~~

**Corrections and rationale:** Restored permutation unit and placebo reallocation without assuming even distribution.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 052 — Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 55–55)

**Location:** Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions, paragraph 3 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Post-hoc matched replacement kept every unaffected peer-present row fixed and replaced assigned-family rows with unused rows from the same client and binary class, preferring the same month. This comparison starts with the actual peer-present sample, whereas ordinary joint absence filters a common training order before taking the budgeted rows. The distinction matters when the next admissible row after exclusion belongs to a different binary class.

**Updated Phrasly version:**

> Rows with any peer present were left unaltered, and all others replaced by further unused rows from the relevant client and with the same binary label, preferably from the same month. Here, of course, the starting point was the set of all rows with at least one peer present. In contrast, for joint absence, rows would be removed from a single randomly-ordered list of all training rows, and then the required number selected. This may make a material difference to the rows selected if the first available row following removals was of the opposite label.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
In post-hoc matched replacement, unaffected peer-present rows were left unaltered, and assigned-family rows replaced by further unused rows from the relevant client and with the same binary label, preferably from the same month. Here, of course, the starting point was the actual peer-present sample. In contrast, for joint absence, rows would be removed from a common randomized training order for each client, and then the required number selected. This may make a material difference to the rows selected if the first available row following removals was of the opposite label.
~~~

**Corrections and rationale:** Only assigned-family rows are replaced from the actual peer-present sample.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 053 — Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 57–57)

**Location:** Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions, paragraph 4 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The exact-dose study started from joint absence. For each assigned family simultaneously, a nested random ordering supplied 0, 10, 25, 50, 100 or 200 examples across eligible peers in total. Each family required at least 200 peer fit rows. Insertions retained client ownership and displaced other rows to preserve each budget. The target received zero examples of its assigned family at every dose. Thus a dose of 50 for a given family can be supplied by one peer or distributed across several. The design varies family counts together, whereas the focal-absence diagnostic varies the omission of one family against the background of the others.

**Updated Phrasly version:**

> All doses began with joint absence. A separate nested randomization determined the total number of rows to be inserted as 0, 10, 25, 50, 100 or 200 for each family to be dosed. As described above, there were a minimum of 200 rows suitable to be dosed for all families. All insertions would therefore be under an existing client, pushing down an equal number of other rows. As expected, no rows belonging to the target's family would be inserted. Hence 50 could range from all from one client to many different clients. All families would therefore be dosed simultaneously. This contrasts with the focal absence diagnostics, where only one family at a time is withheld.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All doses began with joint absence. A separate nested random ordering supplied a total across eligible peers of 0, 10, 25, 50, 100 or 200 for each family to be dosed. Each family required at least 200 peer fit rows. All insertions would therefore be under the original client, displacing an equal number of other rows. No rows belonging to the target's assigned family would be inserted at that target. Hence 50 examples could come from one peer or several. All families would therefore be dosed simultaneously. This contrasts with the focal absence diagnostics, where only one family at a time is withheld.
~~~

**Corrections and rationale:** Clarified per-family peer dose, ownership, target exclusion and displacement. Restored random ordering.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 054 — Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 59–59)

**Location:** Datasets and Controlled-Exposure Study Design › Training Samples and Design Extensions, paragraph 5 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The representation comparison aligned 554,136 applications (170,256 malicious and 383,880 benign) by SHA-256 across LAMDA and McNdroid. Original dimensions were 925 LAMDA static, 2,390 McNdroid static, 2,793 call-graph and 17,483 report-derived features. Representations shared identity partitions and target–family pairs. Restriction to the intersection also changes the population relative to the primary study.

**Updated Phrasly version:**

> A total of 554,136 unique applications (170,256 malware; 383,880 benign) could be matched on SHA-256 between LAMDA and McNdroid. There were 925 LAMDA wide-static, 2,390 McNdroid wide-static, 2,793 call graph and 17,483 report features. As before, the same set of identities and targets and families would be used. Note that this further restricts the set of available applications compared with the main analysis.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
A total of 554,136 unique applications (170,256 malware; 383,880 benign) could be matched on SHA-256 between LAMDA and McNdroid. There were 925 LAMDA static, 2,390 McNdroid static, 2,793 call graph and 17,483 report-derived features. The same identity partitions and target--family pairs were used across representations. Note that this further restricts the set of available applications compared with the main analysis.
~~~

**Corrections and rationale:** Corrected track names and aligned partitions and pairs.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 055 — Datasets and Controlled-Exposure Study Design › Chronological Evaluation

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 63–63)

**Location:** Datasets and Controlled-Exposure Study Design › Chronological Evaluation, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> LAMDA year and month proxy AndroZoo submission time (Haque et al., 2026). Screening client and period combinations for fit, calibration and test support before training yielded a first feasible layout of AppChina and merged Google Play. Excluding invalid dates and identity components spanning roles left 153,680 fit rows before January 2018, 37,945 calibration rows in 2018 and 319,040 test rows from January 2019. Assignment used fit support, followed by checks of absence-arm budgets and test counts. Eight families qualified federation-wide and four met the family-level own-domain criterion.

**Updated Phrasly version:**

> As for the main analysis, we used the LAMDA year and month as a surrogate for the date submitted to AndroZoo (Haque et al., 2026). All possible combinations of client and date range were assessed to provide adequate numbers for fit, calibration and test. Initially this allowed only AppChina and all Google Play stores combined. Removing records with missing or inappropriate year and month, or identities appearing in more than one role, gave 153,680 fit records prior to 2018, 37,945 calibration records during 2018 and 319,040 test records from January 2018. Records were then allocated subject to adequate fit numbers and suitable absence doses and total numbers in test. 8 families satisfied the criteria overall, and 4 within their own domains.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
The chronological analysis used the LAMDA year and month as a surrogate for the date submitted to AndroZoo \parencite{Haque2026}. Combinations of client and date range were assessed to provide adequate numbers for fit, calibration and test. The first feasible layout used AppChina and merged Google Play. Removing records with missing or inappropriate year and month, or identities appearing in more than one role, gave 153,680 fit records prior to 2018, 37,945 calibration records during 2018 and 319,040 test records from January 2019. Assignment used fit support, followed by checks of absence-arm budgets and test counts. Eight families satisfied the criteria federation-wide, and four met the family-level own-domain criterion.
~~~

**Corrections and rationale:** Removed authorial voice. Restored first feasible layout, January 2019 test start, budget checks and support scopes.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 056 — Datasets and Controlled-Exposure Study Design › Chronological Evaluation

**Source file:** `chapter/latex/sections/experimental-design.tex` (lines 65–65)

**Location:** Datasets and Controlled-Exposure Study Design › Chronological Evaluation, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Ten externally specified manifest permissions mapped to verified release columns. Identical permission projections may span roles because grouping used broader features. The wide-static track started from 25,460 upstream LAMDA columns. For each representation, a grouped randomized reference reassigned whole components from the same retained universe in target proportions of 60/20/20. Clients and target assignments remained fixed, but role membership and support changed.

**Updated Phrasly version:**

> 10 manifest permissions were predefined, and all corresponding columns for available releases included. A given set of permissions could appear in more than one role, given the larger number of features defining these. There were 25,460 input columns available from LAMDA. For each representation, all columns within a group were randomly reassigned, drawing from all columns available for that representation, to give 60/20/20 proportions. Hence clients and targets would be unchanged, but roles and numbers of available records altered.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
10 manifest permissions were predefined, and mapped to verified release columns. A given set of permissions could appear in more than one role, given the larger number of features used for grouping. There were 25,460 upstream LAMDA input columns for the wide-static track. For each representation, a grouped randomized reference reassigned whole components from the same retained universe in target proportions of 60/20/20. Hence clients and targets would be unchanged, but roles and numbers of available records altered.
~~~

**Corrections and rationale:** The randomized reference reassigns identity components, never feature columns. Restored wide-static scope.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 057 — Learning and Evaluation Protocol

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 4–4)

**Location:** Learning and Evaluation Protocol, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Models are fit under each exposure using the appropriate fit data, calibrated using benign applications from the same domain, and applied to the fixed test populations.

**Updated Phrasly version:**

> For each exposure, models would be fit on relevant records, calibrated on benigns from the relevant domains, and evaluated on all applicable test records.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For each exposure, models would be fit on relevant records, calibrated on benign applications from the relevant domains, and evaluated on the fixed test populations.
~~~

**Corrections and rationale:** Made the fixed evaluation population explicit.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 058 — Learning and Evaluation Protocol › Learners and Training Schedule

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 8–8)

**Location:** Learning and Evaluation Protocol › Learners and Training Schedule, paragraph 1 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The primary multilayer perceptron used hidden layers of 256 and 64 units, rectified linear activations (ReLU), dropout of 0.1 and one output logit. Adam minimized unweighted binary cross-entropy with logits on shuffled batches of 256, with learning rate 0.001 and zero weight decay. Table 4 gives the schedules. Centralized and federated learners used the same selected rows within each arm. Matching sample budgets leaves optimization steps and computational costs unequal.

**Updated Phrasly version:**

> As default, a multilayer perceptron was used, with 2 hidden layers of 256 and 64 nodes, ReLU transformations and dropout rate 0.1, and 1 final node. All models were trained by Adam to minimize binary log-loss, without sample weights, batch size 256 randomly shuffled each epoch, initial learning rate 0.001 and no L2 penalty. Details of the various regimes are shown in Table 4. Within each arm, centralized and federated models were trained on identical sets of records. However, they would in general differ in the number of iterations and hence running time.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
By default, a multilayer perceptron was used, with 2 hidden layers of 256 and 64 nodes, rectified linear activations (ReLU) and dropout rate 0.1, and 1 output logit. These models were trained by Adam to minimize binary cross-entropy with logits, without sample weights, batch size 256 randomly shuffled each epoch, learning rate 0.001 and zero weight decay. Details of the various regimes are shown in Table~\ref{tab:learning-settings}. Within each arm, centralized and federated models were trained on identical sets of records. However, they would in general differ in the number of iterations and hence running time.
~~~

**Corrections and rationale:** Specified logit loss, ReLU, optimizer settings and schedule link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 059 — Learning and Evaluation Protocol › Learners and Training Schedule

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 29–29)

**Location:** Learning and Evaluation Protocol › Learners and Training Schedule, paragraph 2 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> In each FedAvg round (McMahan et al., 2017), all clients start from the common global parameters. The server averages their trained states by sample size, giving equal weights at 6,000 rows each. FedProx adds μ/2 times the squared Euclidean distance from the round’s starting parameters to each local objective (T. Li et al., 2020), with μ = 0.1. Figure 3 follows the cycle through client-specific calibration and testing.

**Updated Phrasly version:**

> At the start of every round of FedAvg (McMahan et al., 2017), each client is initialized with the current set of global parameters. Clients' final parameters are averaged, weighted by the number of samples available to each, so all clients receive an equal weight of 6,000. As described in T. Li et al. (2020), FedProx additionally penalizes each client's loss function by $\mu/2$ times the squared L2 norm of the difference of its parameters from the initial global parameters. We set $\mu=0.1$. As before, each client is calibrated and evaluated on its test set.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
At the start of every round of FedAvg \parencite{McMahan2017}, each client is initialized with the current set of global parameters. Clients' final parameters are averaged, weighted by the number of samples used by each, so all clients receive equal weight at 6,000 rows each. FedProx additionally penalizes each client's loss function by \(\mu/2\) times the squared Euclidean norm of the difference of its parameters from the round's starting global parameters \parencite{Li2020}, with \(\mu=0.1\). Figure~\ref{fig:training} follows the cycle through client-specific calibration and testing.
~~~

**Corrections and rationale:** Equal weights arise from equal sample counts. Restored round-specific penalty, citation and separate calibration. Removed authorial voice. Weights use sampled counts. Kept the original norm terminology.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 060 — Learning and Evaluation Protocol › Learners and Training Schedule

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 39–39)

**Location:** Learning and Evaluation Protocol › Learners and Training Schedule, paragraph 3 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Fine-tuning adapts parameters, whereas Blend averages the condition-specific local and FedAvg sigmoid scores before calibration. The local-heavy variant weights the local score by 0.75. Linear models have one output logit without hidden layers. Local and centralized boosted trees used histogram fitting, up to 100 trees, depth 6 and learning rate 0.1. Call-graph, report-derived and wide temporal features underwent a 1% positive-prevalence screen and standardization on selected training rows, per client for local models and pooled for shared inputs.

**Updated Phrasly version:**

> As the name suggests, fine-tuning continues to modify the model parameters. In contrast, Blend takes the mean of the local and FedAvg models' uncalibrated sigmoid outputs. For local-heavy, the local model's output is given a weight of 0.75. All linear models consist only of a single logit. All local and global boosted trees used histogram binning, a maximum of 100 iterations, maximum tree depth 6 and learning rate 0.1. All call-graph, reports and wide temporal features were filtered to retain those with at least 1% prevalence among positives, and standardized using the relevant training data, that is, per-client or globally.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
As the name suggests, fine-tuning continues to modify the model parameters. In contrast, Blend takes the mean of the condition-specific local and FedAvg models' uncalibrated sigmoid outputs. For local-heavy, the local model's output is given a weight of 0.75. All linear models consist only of a single logit. All local and centralized boosted trees used histogram binning, a maximum of 100 trees, maximum tree depth 6 and learning rate 0.1. All call-graph, report-derived and wide temporal features were filtered to retain those with positive values in at least 1\% of selected training rows, and standardized using the relevant training data, that is, per client for local models and pooled for shared inputs.
~~~

**Corrections and rationale:** Restored condition-specific blend, centralized tree count and feature-value prevalence over selected rows, as in training.py.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 061 — Learning and Evaluation Protocol › Learners and Training Schedule

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 31–37)

**Location:** Learning and Evaluation Protocol › Learners and Training Schedule, Figure 3 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Clients return trained states for sample-weighted aggregation. A client’s calibration scores determine its threshold after training, which is then applied to held-out test scores.

**Updated Phrasly version:**

> All methods therefore return final model parameters from each client to be averaged. Following calibration, each client chooses a cutoff value based on its own calibration scores, and applies this to its held-out scores.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Clients return final model parameters for sample-weighted averaging. Following calibration, each client chooses a cutoff value based on its own calibration scores, and applies this to its held-out scores.
~~~

**Corrections and rationale:** Limited averaging to the illustrated method and restored sample weighting.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 062 — Learning and Evaluation Protocol › Thresholds and Evaluation Populations

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 43–43)

**Location:** Learning and Evaluation Protocol › Thresholds and Evaluation Populations, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Each arm used the client's benign calibration scores at nominal FPRs of 1%, 5% (primary) and 10%. The threshold was the empirical $1-\alpha$ quantile using the higher adjacent order statistic. Specifically, for $n$ benign scores sorted in ascending order from index zero, the selected index is $\lceil(n-1)(1-\alpha)\rceil$. Adequate support required at least ten expected exceedances (benign calibration count times $\alpha$). Only scores strictly above threshold count as positive. Discretization and ties can shift empirical calibration FPR away from the nominal target. Realized test FPR divides false alarms by all held-out benign applications at that client and can shift further with the score distribution.

**Updated Phrasly version:**

> For all methods, we computed cutoffs corresponding to 1%, 5% and 10% FPR on each client's benign calibration data. Cutoffs were chosen as the $1-\alpha$ empirical quantile, that is, the next-highest value. If there were $n$ total benign scores, ordered so that the lowest was at position 0, the cutoff was therefore the score at position $\lceil(n-1)(1-\alpha)\rceil$. We required an expected number of at least 10 values exceeding this, that is, at least $10/\alpha$ benign scores in the calibration set. All values greater than the cutoff were considered positive predictions. Due to discretization and repeated values, the achieved FPR over the calibration set may differ somewhat from the desired value. Similarly, the achieved FPR over the test set, that is, the number false positives divided by the total number of benign test applications, may differ to a greater or lesser extent.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For all methods, cutoffs were computed at nominal FPRs of 1\%, 5\% (primary) and 10\% on each client's benign calibration data. Cutoffs were chosen as the \(1-\alpha\) empirical quantile, that is, using the higher adjacent order statistic. If there were \(n\) total benign scores, ordered so that the lowest was at position 0, the cutoff was therefore the score at position \(\lceil(n-1)(1-\alpha)\rceil\). Adequate support required at least 10 expected exceedances, that is, at least \(10/\alpha\) benign scores in the calibration set. All values greater than the cutoff were considered positive predictions. Due to discretization and repeated values, the achieved FPR over the calibration set may differ somewhat from the desired value. Similarly, the achieved FPR over the test set, that is, the number of false positives divided by the total number of benign test applications at that client, may differ to a greater or lesser extent.
~~~

**Corrections and rationale:** Removed authorial voice. Restored nominal primary level, higher order statistic and test denominator.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 063 — Learning and Evaluation Protocol › Thresholds and Evaluation Populations

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 45–45)

**Location:** Learning and Evaluation Protocol › Thresholds and Evaluation Populations, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Federation-wide recall assesses coverage even for families with little local test support. Own-domain recall measures detection in the target’s stream. Both apply the target’s threshold and the support rules following Equation 1.

**Updated Phrasly version:**

> These metrics allow estimation of recall over all families of interest in the federation, regardless of how much test data each client has. Recall over the target client's own applications is also of interest. As above, the target client's cutoff is used, and the minimum support criteria of Equation 1 applied.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Federation-wide recall covers families of interest even with little local test support. Own-domain recall over the target client's own applications is also of interest. As above, the target client's cutoff is used, and the minimum support criteria following Equation~\ref{eq:target-recall} applied.
~~~

**Corrections and rationale:** Restored support constraints and equation link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 064 — Learning and Evaluation Protocol › Thresholds and Evaluation Populations

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 47–47)

**Location:** Learning and Evaluation Protocol › Thresholds and Evaluation Populations, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Family-macro recall averages supported target–family cells equally, each using its own positive test count as denominator. Micro-pooled recall divides summed hits by summed trials, giving large families more weight. For a target assigned several families, the client-macro calculation pools those families’ hits and trials before averaging across targets. The family-macro calculation instead gives that target as many contributions as it has supported families. Both conventions differ from weighting each individual application equally across the federation. Nonhidden recall uses each client’s own-domain test malware outside its assigned families, including ineligible labels and potentially families missing from sampled training. Overall recall uses all own-domain malware. Client-macro summaries weight eligible clients equally.

**Updated Phrasly version:**

> Family-macro recall computes the mean over all supported target, family pairs, with the number of corresponding positive test examples as the denominator. Pooling all positives and trials gives micro-pooled recall, so that families with more examples dominate. If a target is associated with multiple families, client-macro recall first sums the number of hits and total trials over these families. Hence a target contributes once to the average over clients; under family-macro, it contributes once per family with sufficient support. Neither of these corresponds to an average over all individual applications. To compute nonhidden recall, we consider all malware appearing in each client's own-domain test set, excluding only those belonging to its nominated families. This may include some mislabelled examples, and families with no examples in the client's sampled training data. Overall recall includes all examples from the client's own-domain test set. As before, client-macro values are an unweighted average over clients meeting the support criteria.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Family-macro recall computes the mean over all supported target--family pairs, with the number of corresponding positive test examples as each pair's denominator. Dividing total hits by total trials gives micro-pooled recall, so that families with more examples receive more weight. If a target is associated with multiple families, client-macro recall first sums the number of hits and total trials over these families. Hence a target contributes once to the average over clients; under family-macro, it contributes once per family with sufficient support. Neither of these corresponds to an average over all individual applications. Nonhidden recall considers all malware appearing in each client's own-domain test set, excluding only those belonging to its nominated families. This may include ineligible labels, and families with no examples in the client's sampled training data. Overall recall includes all malware from the client's own-domain test set. As before, client-macro values are an unweighted average over clients meeting the support criteria.
~~~

**Corrections and rationale:** Restored hits over trials, ineligible labels and malware-only denominator. Removed authorial voice.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 065 — Learning and Evaluation Protocol › Thresholds and Evaluation Populations

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 49–49)

**Location:** Learning and Evaluation Protocol › Thresholds and Evaluation Populations, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Worst-client recall is the minimum federation-wide unseen recall over supported targets per arm. The anchored comparison follows the locally weakest target across arms within seed. Worst-client FPR is the maximum client test FPR. Area under the receiver operating characteristic (ROC) curve (AUROC) and average precision summarize ranking, averaged equally over own-domain clients with both test classes.

**Updated Phrasly version:**

> Worst-client recall is the minimum, over all supported targets, of the federation-wide recall on unseen data. As with worst-client, the anchor is determined as the worst-performing target over arms, but restricted to those in the seed. Worst-client FPR is the maximum FPR over clients' test sets. AUROC and average precision are also reported, as a simple average over all own-domain clients, including both classes.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Worst-client recall is the minimum, over all supported targets, of the federation-wide recall on unseen families per arm. The anchored comparison follows the locally weakest target across arms within seed. Worst-client FPR is the maximum FPR over clients' test sets. Area under the receiver operating characteristic (ROC) curve (AUROC) and average precision are also reported, as a simple average over all own-domain clients with both test classes.
~~~

**Corrections and rationale:** Restored local anchor within seed, per-arm minimum, AUROC expansion and both-class eligibility.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 066 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 53–53)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 1 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Paired arms align seed, partition, family assignments, configured budgets, calibration rows and test population. Selected training rows, fitted parameters, scores and thresholds can differ. Unless specified otherwise, 95% bias-corrected and accelerated (BCa) intervals use 9,999 bootstrap resamples of paired seed differences to capture asymmetry in the sampling distribution of their mean (Zhang, 2026). Resampling seeds with replacement preserves each within-seed comparison, including the common evaluation cases. Resampling individual applications as if they came from independent model fits would discard this pairing. Intervals are pointwise and are omitted for fewer than three pairs, constant differences or degenerate or nonfinite limits.

**Updated Phrasly version:**

> All arms will have identical seeds, data partitions, assignment to families, budget specifications and number of calibration rows, and test set. In general there will be differences in the number and identity of rows used for training, learned parameters, resulting scores and chosen cut-offs. All reported 95% BCa confidence intervals are based on 9,999 bootstraps of the differences between paired arms, allowing for skewness. Bootstrapping over seeds retains all comparisons made common to each seed. Bootstrapping over individual applications would assume independent training. No interval will be reported if there are fewer than 3 pairs, all differences are equal, or one or both limits are infinite.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Paired arms will have identical seeds, data partitions, assignment to families, budget specifications, calibration rows, and test set. In general there may be differences in the identity of rows used for training, learned parameters, resulting scores and chosen cut-offs. Unless specified otherwise, pointwise 95\% bias-corrected and accelerated (BCa) confidence intervals are based on 9,999 bootstraps of the paired seed differences, allowing for skewness in the sampling distribution of their mean \parencite{Zhang2026}. Bootstrapping over seeds retains all comparisons made common to each seed. Bootstrapping over individual applications would assume independent training. No interval will be reported if there are fewer than 3 pairs, all differences are equal, or limits are degenerate or nonfinite.
~~~

**Corrections and rationale:** Restored seed pairing, identical calibration rows, BCa expansion, citation and interval exclusions.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 067 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 55–56)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 2 of 6 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Only the three primary FedAvg contrasts share the primary Holm adjustment. Exact two-sided Wilcoxon signed-rank tests (Hemerik, 2026, Section 3.6) encountered no zeros or tied absolute differences in those contrasts. The implementation excludes zero differences, assigns average ranks to ties and uses no continuity correction. An all-zero comparison returns p = 1. With ties or zeros the usual exact reference distribution need not apply. Sensitivities include exact two-sided binomial sign tests excluding zeros and paired t intervals (nine degrees of freedom for ten pairs). Within each seed, 2,000 paired identity-cluster resamples give percentile intervals for micro-pooled CTK conditional on fitted scores and thresholds. The study uses 3 pp for practical CTK relevance and 2 pp tolerances for absolute mean nonhidden recall change, mean FPR increase versus local and absolute macro FPR deviation from nominal. These are study conventions. Meeting a mean tolerance does not establish statistical equivalence or ensure that every client meets it.

**Updated Phrasly version:**

> Only the 3 principal contrasts of variants of FedAvg are subject to the principal Holm adjustment. There were no zeros or ties in the absolute differences, so the exact distribution could be used for the 2-sided Wilcoxon signed rank test (Hemerik, 2026, §3.6). Zeros are removed and ties given mid-ranks; no continuity correction is applied. If all values were 0, p would be 1. In the presence of zeros and ties, the exact null distribution may be altered. As sensitivity analyses, we report the exact 2-sided binomial test on the non-zero differences, and 95% CI under a paired t distribution (8 df if 9 pairs, 9 df if 10 pairs). For micro-pooled CTK, holding fixed all learned scores and cut-offs, 2,000 bootstraps over identities are made within each seed. We consider a 3 pp difference in CTK to be practically significant. We set tolerances of 2 pp for the mean decrease in nonhidden recall from local, the mean increase in FPR over local, and mean absolute difference from the nominal level of FPR under macro averaging. None of these imply equivalence or an upper bound for any individual client.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Only the 3 principal FedAvg contrasts are subject to the principal Holm adjustment. There were no zeros or ties in the absolute differences, so the exact distribution could be used for the 2-sided Wilcoxon signed-rank test \parencite[Section~3.6]{Hemerik2026}. Zeros are removed and ties given mid-ranks; no continuity correction is applied. If all values were 0, the result would be \(p=1\). In the presence of zeros or ties, the exact null distribution may be altered. Sensitivity analyses include exact 2-sided binomial sign tests on the non-zero differences and paired \(t\) intervals (9 df for 10 pairs). For micro-pooled CTK, holding fixed all learned scores and cut-offs, 2,000 paired identity-cluster resamples give percentile intervals within each seed. The study uses 3 pp for practical CTK relevance and 2 pp tolerances for the absolute mean change in nonhidden recall from local, the mean increase in FPR over local, and absolute deviation of macro FPR from nominal. None of these imply equivalence or an upper bound for any individual client.
~~~

**Corrections and rationale:** Removed authorial voice. Restored primary family, signed ranks, paired identity clusters, percentile intervals and absolute mean tolerances. Removed duplicated subject.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 068 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 57–57)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 3 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Seeds 100–109, salt zero, federation-wide client-macro FedAvg CTK, pooling and total gain at 5% nominal FPR (RQ1).

**Updated Phrasly version:**

> Seeds 100-109 with salt 0: client-macro, federation-wide pooled FedAvg CTK and total improvement under 5% target FPR (RQ1).

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Seeds 100--109 with salt 0: client-macro, federation-wide FedAvg CTK, pooling and total improvement under 5\% target FPR (RQ1).
~~~

**Corrections and rationale:** Separated the three primary contrasts and restored range.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 069 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 58–58)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 4 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Replication families, learners, budgets, grouping, salts, support and operating points probe robustness (RQ2–RQ4).

**Updated Phrasly version:**

> Variations in family, learner, budget, pooling, salt, range of supported classes and cut-off chosen (RQ2-RQ4).

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Variations in replication families, learner, budget, grouping, salt, support and operating point (RQ2--RQ4).
~~~

**Corrections and rationale:** Restored grouping, replication and operating points.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 070 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 59–59)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 5 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Fresh seeds cover permutation (200–209), expanded families (300–309), exact dose (310–319), placebo and robust aggregation (320–329), and aligned representations (330–339), each with separate endpoints.

**Updated Phrasly version:**

> Additional new seeds: 200-209 to allow a permutation test; 300-309 additional families; 310-319 pre-specified budget; 320-329 placebo and alternative aggregation rules; 330-339 common representation. Each set of seeds has additional endpoints.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Additional new seeds: 200--209 to allow a permutation test; 300--309 additional families; 310--319 exact dose; 320--329 placebo and robust aggregation; 330--339 aligned representations. Each set of seeds has separate endpoints.
~~~

**Corrections and rationale:** Restored exact dose, robust aggregation, aligned representations and seed ranges.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 071 — Learning and Evaluation Protocol › Paired Inference and Evidence Status

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 60–61)

**Location:** Learning and Evaluation Protocol › Paired Inference and Evidence Status, paragraph 6 of 6 flagged body paragraphs in this section; list item (run-in label removed)

**Original Pangram-flagged text:**

> Matched replacement (320–329), negative-transfer reanalysis, calibration and inference diagnostics, and retrospective chronology (340–349) address alternative explanations and limits.

**Updated Phrasly version:**

> Further new seeds: 320-329 matched replacements; re-analysis of negative transfer; calibration; further assessment of the inference; and historical sequence of decisions 340-349.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Matched replacements (320--329); re-analysis of negative transfer; calibration; further assessment of the inference; and retrospective chronology (340--349).
~~~

**Corrections and rationale:** Matched replacement reuses seeds. Restored retrospective chronology and ranges.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 072 — Learning and Evaluation Protocol › Reproducibility

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 65–65)

**Location:** Learning and Evaluation Protocol › Reproducibility, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The repository at https://github.com/naslouby-salahe/ctk-android archives evidence at 36807f0, generated with execution and analysis revision 9bf24e3.

**Updated Phrasly version:**

> All relevant information is available in the GitHub repository https://github.com/naslouby-salahe/ctk-android, commit 36807f0. Scripts and settings correspond to revision 9bf24e3.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Archived evidence is available in the GitHub repository \url{https://github.com/naslouby-salahe/ctk-android}, commit \href{https://github.com/naslouby-salahe/ctk-android/tree/36807f022c98d82137e18537a38ee8ae7908c64b}{\texttt{36807f0}}. Execution and analysis correspond to revision \href{https://github.com/naslouby-salahe/ctk-android/tree/9bf24e3d5e061e98cd6c961a836eb081fbbefd81}{\texttt{9bf24e3}}.
~~~

**Corrections and rationale:** Preserved exact repository links and separated evidence from execution revision.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 073 — Learning and Evaluation Protocol › Reproducibility

**Source file:** `chapter/latex/sections/evaluation-protocol.tex` (lines 67–67)

**Location:** Learning and Evaluation Protocol › Reproducibility, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The archived Linux environment used Python 3.12.3, PyTorch 2.14.0 (CUDA 13.0 build), NumPy 2.5.3, Polars 1.44.2 and scikit-learn 1.9.1. Reproduction requires the fingerprinted inputs, locked dependencies and resolved configurations. For replication, the data directory instructions specify the LAMDA files, AndroZoo metadata snapshot and McNdroid inputs. The temporal wide-static study also requires the wider LAMDA release. At the execution revision, uv sync --locked resolves dependencies. The uv run ctk-android interface provides doctor for environment validation, preprocess for data preparation and plan with the relevant mode for enumerating runs. The campaign and report commands execute the planned matrix and assemble evidence, respectively. Compare resolved configurations, run keys, input fingerprints and output digests against the corresponding manifests before matching any reported estimate.

**Updated Phrasly version:**

> All experiments were conducted on an archived Linux image with Python 3.12.3, PyTorch 2.14.0+cu130, NumPy 2.5.3, Polars 1.44.2 and sklearn 1.9.1. All inputs, package versions and other options are fingerprinted, so should be trivial to reproduce. As described in the data README, this requires various LAMDA data sets, an AndroZoo dump, and McNdroid. In addition, the wide-static experiment needs the full set of LAMDA data. Given the commit of interest, all required packages can be installed using uv sync --locked. Then, uv run ctk-android doctor will check various aspects of the installation, preprocess will download and process required data, and plan (with appropriate arguments) will list all desired runs. campaign will perform these runs, and report will collect results and other information. All relevant details of the run setup, unique run identifiers, input and result hashes should agree with those listed in the associated manifest files.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
The archived Linux environment used Python 3.12.3, PyTorch 2.14.0 (CUDA 13.0 build), NumPy 2.5.3, Polars 1.44.2 and scikit-learn 1.9.1. Reproduction requires the fingerprinted inputs, locked dependencies and resolved configurations. As described in the data README, this requires the LAMDA files, an AndroZoo metadata snapshot, and McNdroid. In addition, the wide-static experiment needs the wider LAMDA release. At the execution revision, all required packages can be installed using \texttt{uv sync -}\texttt{-locked}. Then, \texttt{uv run ctk-android} \texttt{doctor} will check various aspects of the installation, \texttt{preprocess} will process required data, and \texttt{plan} (with appropriate arguments) will list all desired runs. \texttt{campaign} will perform these runs, and \texttt{report} will collect results and other information. All relevant details of the run setup, unique run identifiers, input and result hashes should agree with those listed in the associated manifest files.
~~~

**Corrections and rationale:** Restored environment, reproduction prerequisites and command formatting. Removed unsupported download and ease claims.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 074 — Experimental Results

**Source file:** `chapter/latex/sections/results.tex` (lines 4–4)

**Location:** Experimental Results, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The primary analysis separates exposure and pooling before examining specificity, client trade-offs and robustness. Unless indicated, results use 5% nominal FPR and brackets give paired 95% BCa intervals. Recall and FPR contrasts are in percentage points.

**Updated Phrasly version:**

> We first consider exposure and the benefits of pooling, then the precision-recall trade-off for individual clients, and finally robustness. All values are therefore at 5% nominal FPR, with 95% BCa confidence intervals for the paired effect, unless otherwise stated. Differences of recall and FPR are expressed in percentage points (pp).

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
The analysis first considers exposure and pooling, then specificity and trade-offs for individual clients, and finally robustness. All values are therefore at 5\% nominal FPR, with brackets giving 95\% BCa confidence intervals for the paired effect, unless otherwise stated. Differences of recall and FPR are expressed in percentage points (pp).
~~~

**Corrections and rationale:** Removed authorial voice and restored specificity and client trade-offs.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 075 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 8–8)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Federation-wide client-macro unseen recall rose from 50.90% locally to 52.41% under FedAvg with assigned families absent and 64.36% with peers exposed. Table 5 and Figure 4 show that CTK accounted for 11.96 pp of the 13.46 pp total gain. CTK was positive in all ten seeds. Both CTK and total gain had Holm-adjusted signed-rank p = .00586. Pooling was positive in seven seeds (pHolm = .322), but its interval spans zero, allowing either loss or gain. An exact sign test (p = .00195) and paired t interval [8.28, 15.63] pp also support positive CTK.

**Updated Phrasly version:**

> For all clients' unseen families, mean recall increased from 50.90% for local to 52.41% for FedAvg without peers, to 64.36% with peers. As shown in Table 5 and Figure 4, CTK contributed 11.96 pp, out of an increase of 13.46 pp. All 10 seeds showed an improvement due to CTK. The paired signed-rank tests both gave pHolm = .00586 for CTK and overall improvement. 7 out of 10 seeds showed improvement due to pooling alone (pHolm = .322), and the CI includes both small decreases and increases. The one-sided exact sign test gave p = .00195, and the 95% CI for the paired t-test was [8.28, 15.63] pp.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Federation-wide client-macro unseen recall increased from 50.90\% for local to 52.41\% for FedAvg with assigned families absent everywhere, to 64.36\% with peers exposed. As shown in Table~\ref{tab:primary-effects} and Figure~\ref{fig:primary}, CTK contributed 11.96 pp, out of an increase of 13.46 pp. All 10 seeds showed an improvement due to CTK. The paired signed-rank tests both gave \(p_{\mathrm{Holm}} = .00586\) for CTK and overall improvement. 7 out of 10 seeds showed improvement due to pooling alone (\(p_{\mathrm{Holm}} = .322\)), and the CI includes both small decreases and increases. The two-sided exact sign test gave \(p = .00195\), and the paired \(t\) interval was [8.28, 15.63] pp.
~~~

**Corrections and rationale:** Restored joint absence, macro scope, links, Holm notation and two-sided sign test. Fixed paired interval terminology.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 076 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 10–31)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, Table 5 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Entries are paired effects across ten seeds at nominal 5% FPR. The confirmatory test family comprises the three contrasts in the first metric row. The other rows explore alternative summaries of unseen-family recall. Rounding is applied after computing the decomposition.

**Updated Phrasly version:**

> Values show paired differences, mean over 10 seeds, at 5% nominal FPR. The first row gives the pre-specified confirmatory contrasts. Subsequent rows are other ways of summarising performance on unseen families. Values were rounded after decomposition.

**Status:** Completed

**Integration:** A — Accepted

**Final LaTeX span:**

~~~latex
Values show paired differences, mean over 10 seeds, at 5\% nominal FPR. The first row gives the pre-specified confirmatory contrasts. Subsequent rows are other ways of summarising performance on unseen families. Values were rounded after decomposition.
~~~

**Corrections and rationale:** None.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 077 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 41–41)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Full-exposure FedAvg reached 67.64%. Separately, centralized training yielded CTK of +13.10 pp [10.29, 16.70] and total gain of +15.17 pp [9.69, 19.21] under the same sample budgets.

**Updated Phrasly version:**

> Allowing all peers gave a mean recall of 67.64%. For comparison, with equivalent numbers of training examples, centralized achieved CTK +13.10 pp [10.29, 16.70], and an overall improvement of +15.17 pp [9.69, 19.21].

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Full exposure with FedAvg gave a mean recall of 67.64\%. For comparison, with equivalent numbers of training examples, centralized training achieved CTK +13.10 pp [10.29, 16.70], and an overall improvement of +15.17 pp [9.69, 19.21].
~~~

**Corrections and rationale:** Full exposure lifts target exclusions too. Identified both learners.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 078 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 33–39)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, Figure 4 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> The left panel shows seed-mean recall for the local comparator and three FedAvg arms. The local comparator uses the target’s peer-present fit subset. Both panels use federation-wide unseen recall, averaged over target clients at nominal 5% FPR. Whiskers on paired effects show 95% BCa intervals.

**Updated Phrasly version:**

> Left: mean recall over seeds, for local and each variant of FedAvg. For local, this is over the subset of fits including peers. Recall is over all unseen families for target clients, mean over clients, at 5% nominal FPR. Right: paired differences from local, with 95% BCa CI.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Left: mean recall over seeds, for local and each of the three arms of FedAvg. For local, the fit subset is the target's under peer presence. Both panels show federation-wide unseen recall for target clients, mean over clients, at 5\% nominal FPR. Right: paired effects with whiskers showing 95\% BCa intervals.
~~~

**Corrections and rationale:** Restored local fit subset and paired contrasts, which include comparisons beyond local.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 079 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 43–43)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Within clients’ own domains, pooling of −7.60 pp offset much of the +10.85 pp CTK, leaving +3.26 pp overall. Weighting also matters. The federation-wide family-macro estimate of +12.44 pp fell to +6.58 pp [4.64, 8.65] under micro pooling, which emphasizes families with many test cases.

**Updated Phrasly version:**

> Pooling decreased performance by 7.60 pp on each client's own families, almost negating the benefit of CTK, for an overall benefit of only 3.26 pp. Further, pooling by family-macro over all clients gave 12.44 pp, whereas micro gave only 6.58 pp [4.64, 8.65], that is, weighted towards families with large numbers of examples.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Pooling contributed \(-7.60\) pp within clients' own domains, offsetting much of the +10.85 pp CTK, for an overall benefit of only +3.26 pp. Further, federation-wide family-macro CTK was +12.44 pp, whereas micro pooling gave only +6.58 pp [4.64, 8.65], that is, weighted towards families with large numbers of examples.
~~~

**Corrections and rationale:** Restored own-domain aggregate and +10.85 pp CTK. Weighting concerns CTK, not residual pooling.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 080 — Experimental Results › Primary Decomposition and Natural Scarcity

**Source file:** `chapter/latex/sections/results.tex` (lines 45–45)

**Location:** Experimental Results › Primary Decomposition and Natural Scarcity, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Natural scarcity yielded +11.19 pp [9.46, 12.59] for exposure and +9.66 pp [6.64, 12.71] for pooling, both positive in every seed, with +20.85 pp [16.68, 23.87] total. Own-domain exposure was +9.79 pp [6.92, 12.51] and pooling −4.66 pp [−6.71, −2.11]. The contrast includes scarce target-side examples as well as peer exposure. Eligibility and test counts differed between protocols (99 seed–target–family triplets versus 70 controlled), while paired arms within each protocol evaluated the same cases. Target-side examples entered the peer-present training sample in 93 of the 99 natural assignments and in none of the 70 controlled assignments. The larger natural-scarcity total therefore describes a different population and a different exposure rule.

**Updated Phrasly version:**

> Natural scarcity gave +11.19 pp [9.46, 12.59] due to exposure, and +9.66 pp [6.64, 12.71] due to pooling. All values were positive for each of the 10 seeds. Overall, the improvement was +20.85 pp [16.68, 23.87]. Within domain, the corresponding values were +9.79 pp [6.92, 12.51] and −4.66 pp [−6.71, −2.11]. As discussed, this difference would also reflect inclusion of some target-side examples under natural scarcity. There were more eligible seed-target-family triplets under natural scarcity (99) than under controlled absence (70). However, the two arms compared within each protocol would of course act on identical numbers of examples. All but 6 of the 99 target-side examples were included in the peer-present training set under natural scarcity; none were included under controlled absence. So the overall result for natural scarcity would be expected to apply to quite different numbers of clients and examples.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Natural scarcity gave +11.19 pp [9.46, 12.59] due to exposure, and +9.66 pp [6.64, 12.71] due to pooling. Both contrasts were positive for each of the 10 seeds. Overall, the improvement was +20.85 pp [16.68, 23.87]. Within domain, the corresponding values were +9.79 pp [6.92, 12.51] and \(-4.66\) pp [\(-6.71\), \(-2.11\)]. As discussed, this difference would also reflect inclusion of some target-side examples under natural scarcity. There were more eligible seed--target--family triplets under natural scarcity (99) than under controlled absence (70). Test counts differed between protocols, but paired arms within each protocol evaluated the same cases. Target-side examples entered the peer-present training sample in 93 of the 99 natural assignments and in none of the 70 controlled assignments. The larger natural-scarcity total therefore describes a different population and a different exposure rule.
~~~

**Corrections and rationale:** Restored same cases within pairs, differing test counts and 93 assignments rather than individual examples.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 081 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 49–49)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, paragraph 1 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Random groups of comparable size produced little federation-wide FedAvg gain in either the original ten seeds (+0.30 pp [−0.36, 1.02]) or ten fresh seeds (−0.21 pp [−0.83, 0.51]). Only the fresh study’s prespecified own-domain endpoint supported the planned equivalence conclusion, with −0.07 pp [−0.77, 0.60] wholly inside ±3 pp. The original federation-wide permutation was a confirmatory control outside the three primary tests. The retrospective own-domain estimate for those seeds was +1.07 pp [−0.12, 3.04], with an upper limit slightly beyond the margin. Figure 5 compares federation-wide results across controls.

**Updated Phrasly version:**

> Grouping clients at random into similar-sized groups did not lead to any substantial overall improvement with FedAvg, either for the original 10 seeds (+0.30 pp [−0.36, 1.02]) or for a further 10 newly generated seeds (−0.21 pp [−0.83, 0.51]). As planned, only the own-domain result for these new seeds met the pre-specified criterion for concluding equivalence to zero, namely an estimate and CI within ±3 pp (−0.07 pp [−0.77, 0.60]). The overall permutation result for the original 10 seeds was a secondary check. Its own-domain result, calculated retrospectively, was +1.07 pp [−0.12, 3.04], so the upper whisker extended just beyond ±3 pp. Overall results for all three types of control are shown in Figure 5.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Randomly permuting family labels while preserving group sizes did not lead to any substantial federation-wide improvement with FedAvg, either for the original 10 seeds (+0.30 pp [\(-0.36\), 1.02]) or for a further 10 newly generated seeds (\(-0.21\) pp [\(-0.83\), 0.51]). As planned, only the own-domain result for these new seeds met the pre-specified criterion for concluding equivalence to zero, namely an estimate and CI within \(\pm 3\) pp (\(-0.07\) pp [\(-0.77\), 0.60]). The federation-wide permutation result for the original 10 seeds was a confirmatory control outside the three primary tests. Its own-domain result, calculated retrospectively, was +1.07 pp [\(-0.12\), 3.04], so the upper whisker extended just beyond \(\pm 3\) pp. Federation-wide results across controls are shown in Figure~\ref{fig:controls}.
~~~

**Corrections and rationale:** Family labels were shuffled. Restored confirmatory control status, margin and figure scope.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 082 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 51–51)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, paragraph 2 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Across both family sets within seed, substituting other coherent families at peers gave −0.54 pp [−1.36, 0.20] against joint absence. Correct exposure exceeded placebo by +10.04 pp [8.35, 12.28], positive in all ten seeds. The set-specific estimates were +14.45 pp for primary and +5.82 pp for replication families.

**Updated Phrasly version:**

> With other families present at peer sites, but all from one of the two coherent sets, the result against joint absence was −0.54 pp [−1.36, 0.20], averaged over the two sets. As expected, correct exposure gave a large benefit compared with placebo, +10.04 pp [8.35, 12.28] and positive for all 10 seeds. By set, the estimates were +14.45 pp for the primary and +5.82 pp for the replication families.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
With other coherent families substituted at peer sites, the result against joint absence was \(-0.54\) pp [\(-1.36\), 0.20], averaged over the two sets within seed. Correct exposure gave a large benefit compared with placebo, +10.04 pp [8.35, 12.28] and positive for all 10 seeds. By set, the estimates were +14.45 pp for the primary and +5.82 pp for the replication families.
~~~

**Corrections and rationale:** Restored wrong-family substitution and within-seed averaging.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 083 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 61–61)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, paragraph 3 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Holding client, sample size and binary class fixed in a post-hoc comparison yielded federation-wide FedAvg gains of +11.60 pp [9.97, 13.55] for primary and +5.73 pp [4.00, 7.99] for replication families. The combined gain was +8.61 pp [7.46, 10.00], positive in every seed, and +7.10 pp [4.93, 10.15] within domains. Class balance alone therefore offers an incomplete explanation.

**Updated Phrasly version:**

> With the same clients, number of examples per client and equal numbers of positives and negatives, post-hoc overall gains with FedAvg were +11.60 pp [9.97, 13.55] for the primary and +5.73 pp [4.00, 7.99] for the replication families. Combined, the gain was +8.61 pp [7.46, 10.00], again positive for all 10 seeds; within domain, +7.10 pp [4.93, 10.15]. So equal numbers of positives and negatives would not fully account for the benefit.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
With the same clients, number of examples per client and unchanged binary class counts per client, post-hoc federation-wide gains with FedAvg were +11.60 pp [9.97, 13.55] for the primary and +5.73 pp [4.00, 7.99] for the replication families. Combined, the gain was +8.61 pp [7.46, 10.00], again positive for all 10 seeds; within domain, +7.10 pp [4.93, 10.15]. So class balance alone would not fully account for the benefit.
~~~

**Corrections and rationale:** Matching holds class counts fixed without imposing a 50/50 split.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 084 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 63–63)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, paragraph 4 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Across 70 primary FedAvg family pairs, CTK was +12.44 pp after arm-specific calibration and +12.77 pp at equal empirical FPR by ROC interpolation. Applying the absent-arm threshold to both arms gave +17.33 pp but increased realized FPR by 1.61 pp. Equal numerical thresholds need not imply equal alert rates. Interpolation uses test negatives and cannot serve as prospective calibration.

**Updated Phrasly version:**

> For the 70 primary families under FedAvg, the mean gain from CTK was +12.44 pp using a cut-off calibrated separately for each arm, and +12.77 pp using a common cut-off to give equal empirical FPRs. Using the cut-off corresponding to the absent arm for both arms gave +17.33 pp, at the expense of a higher empirical FPR, by a mean of 1.61 pp. It is thus not surprising that equal cut-offs may give unequal FPRs. Note also that this method of interpolation relies on negatives only, and so would not be appropriate for choosing a cut-off.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For the 70 primary family pairs under FedAvg, the mean gain from CTK was +12.44 pp using a cut-off calibrated separately for each arm, and +12.77 pp using ROC interpolation to give equal empirical FPRs. Using the cut-off corresponding to the absent arm for both arms gave +17.33 pp, at the expense of a higher empirical FPR, by a mean of 1.61 pp. It is thus not surprising that equal cut-offs may give unequal FPRs. Note also that this method of interpolation relies on test negatives, and so would not be appropriate for prospective calibration.
~~~

**Corrections and rationale:** Restored family pairs and retrospective ROC interpolation, distinct from a common threshold.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 085 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 53–59)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, Figure 5 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Whiskers show paired 95% BCa intervals at nominal 5% FPR. Permutations use client-macro recall. The placebo pools eligible family pairs from both sets within seed, and matched replacement reports each set separately. The shaded ±3 pp band marks the practical margin. The prospective permutation study applied its prespecified equivalence criterion to its own-domain endpoint.

**Updated Phrasly version:**

> Whiskers are 95% BCa confidence intervals for paired differences, all at 5% FPR. For the permutation controls, the statistic is client-macro recall. For placebo, eligible pairs of families from both sets are pooled within seed; for matched replacement, results are given separately for each set. Shading indicates ±3 pp. As described, the equivalence test was prespecified to be applied to the own-domain result in the prospective permutation study.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Whiskers are 95\% BCa confidence intervals for paired differences, all at nominal 5\% FPR. For the permutation controls, the statistic is client-macro recall. For placebo, eligible target--family pairs from both sets are pooled within seed; for matched replacement, results are given separately for each set. Shading indicates the \(\pm 3\) pp practical margin. As described, the equivalence test was prespecified to be applied to the own-domain result in the prospective permutation study.
~~~

**Corrections and rationale:** Restored nominal FPR, family-pair unit and practical margin.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 086 — Experimental Results › Attribution, Replacement, and Calibration

**Source file:** `chapter/latex/sections/results.tex` (lines 65–65)

**Location:** Experimental Results › Attribution, Replacement, and Calibration, paragraph 5 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Keeping ordinary target exclusions while removing only the focal family from peers gave a post-hoc peer-present minus focal-absence contrast of +10.70 pp [8.33, 13.82]. Focal absence exceeded joint absence by +1.26 pp [0.09, 2.75] in the client-macro analysis. Other families’ availability therefore matters. In separate prospective aggregation comparisons across both family sets, mean, trimmed mean and coordinate median yielded +9.50, +9.16 and +13.76 pp CTK, respectively.

**Updated Phrasly version:**

> With standard targets excluded and only the focal family removed from the peers, the corresponding post-hoc contrast (peers present, focal absent) was +10.70 pp [8.33, 13.82]. For client-macro, focal absent was higher than all absent by +1.26 pp [0.09, 2.75], indicating that the other families are useful. Aggregating over all clients prospectively, the mean, 10% trimmed mean and coordinate median over the two sets of families were all higher with CTK by 9.50, 9.16 and 13.76 pp.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
With standard target exclusions retained and only the focal family removed from the peers, the corresponding post-hoc contrast (peer presence minus focal absence) was +10.70 pp [8.33, 13.82]. For client-macro, focal absent was higher than all absent by +1.26 pp [0.09, 2.75], indicating that the availability of other families matters in this comparison. In separate prospective aggregation comparisons across both family sets, mean, trimmed mean and coordinate median yielded +9.50, +9.16 and +13.76 pp CTK, respectively.
~~~

**Corrections and rationale:** Restored target exclusions, subtraction direction and separate aggregation study without unsupported trim rate. Limited the inference to this contrast.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 087 — Experimental Results › Learning Strategies and Competing Detection Objectives

**Source file:** `chapter/latex/sections/results.tex` (lines 69–69)

**Location:** Experimental Results › Learning Strategies and Competing Detection Objectives, paragraph 1 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Table 6 shows the highest federation-wide recall for centralized learning and highest own-domain unseen and nonhidden recall for Blend. FedAvg raised minimum federation-wide recall by +14.88 pp [8.76, 22.64] versus local. The minimum can shift between clients. Following the locally weakest client instead gave +16.05 pp [9.25, 25.90] in a post-hoc check.

**Updated Phrasly version:**

> Centralized achieved the best federation-wide recall, and Blend the best unseen and nonhidden recall on its own domain (Table 6). FedAvg improved the minimum over all clients of federation-wide recall by +14.88 pp [8.76, 22.64] compared with local. As noted above, this minimum may be achieved by different clients. Taking the minimum over all clients for each locally-worst client gave +16.05 pp [9.25, 25.90] (post-hoc).

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Centralized learning achieved the best federation-wide recall, and Blend the best unseen and nonhidden recall within domains (Table~\ref{tab:strategy-outcomes}). FedAvg improved the minimum over all clients of federation-wide recall by +14.88 pp [8.76, 22.64] compared with local. As noted above, this minimum may be achieved by different clients. Following the locally weakest client across arms gave +16.05 pp [9.25, 25.90] (post-hoc).
~~~

**Corrections and rationale:** Restored anchored follow-up and table link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 088 — Experimental Results › Learning Strategies and Competing Detection Objectives

**Source file:** `chapter/latex/sections/results.tex` (lines 96–96)

**Location:** Experimental Results › Learning Strategies and Competing Detection Objectives, paragraph 2 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> FedAvg reduced own-domain nonhidden recall by 3.61 pp [−4.50, −2.85] relative to local training. All ten seeds showed a loss and the mean exceeded the 2 pp tolerance in magnitude. Overall own-domain malware recall fell by 3.39 pp [−4.18, −2.69], despite better unseen-family detection. Changes in mean FPR (+0.11 pp [−0.10, 0.26]) and maximum FPR (+0.25 pp [−0.06, 0.54]) were small.

**Updated Phrasly version:**

> However, FedAvg decreased own-domain nonhidden recall by 3.61 pp [−4.50, −2.85] compared with local. All 10 seeds decreased, and the mean decrease was greater than 2 pp. Hence, overall own-domain recall decreased by 3.39 pp [−4.18, −2.69], even though unseen recall increased. Mean and maximum FPR increased only slightly, by 0.11 pp [−0.10, 0.26] and 0.25 pp [−0.06, 0.54].

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
However, FedAvg decreased own-domain nonhidden recall by 3.61 pp [\(-4.50\), \(-2.85\)] compared with local. All 10 seeds showed a decrease, and the mean decrease was greater than the 2 pp tolerance. Overall own-domain malware recall decreased by 3.39 pp [\(-4.18\), \(-2.69\)], even though unseen recall increased. Mean and maximum FPR increased only slightly, by +0.11 pp [\(-0.10\), 0.26] and +0.25 pp [\(-0.06\), 0.54].
~~~

**Corrections and rationale:** Restored tolerance and malware scope. The decreases are paired observations.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 089 — Experimental Results › Learning Strategies and Competing Detection Objectives

**Source file:** `chapter/latex/sections/results.tex` (lines 98–98; approximate match: passage contains math, a float note or a partial paragraph)

**Location:** Experimental Results › Learning Strategies and Competing Detection Objectives, paragraph 3 of 5 flagged body paragraphs in this section; flagged sentences only (rest of the paragraph is not flagged by Pangram)

**Original Pangram-flagged text:**

> These contrasts compare peer presence with joint absence for each learner. The nonhidden changes instead compare each learner with local training.

**Updated Phrasly version:**

> All contrasts are therefore with peers present versus all absent. For the nonhidden targets, each method is compared with local.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
CTK contrasts are therefore with peer presence versus joint absence for each learner. For the nonhidden recall changes, each method is compared with local training.
~~~

**Corrections and rationale:** Restricted joint absence comparison to CTK within learner.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 090 — Experimental Results › Learning Strategies and Competing Detection Objectives

**Source file:** `chapter/latex/sections/results.tex` (lines 100–100)

**Location:** Experimental Results › Learning Strategies and Competing Detection Objectives, paragraph 4 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> In a separate personalization comparison (seeds 350–359), a blend with 75% of the weight on the local score increased nonhidden recall by +1.81 pp [1.16, 2.51] and worst-client unseen recall by +4.59 pp [1.19, 7.61] versus its own local baseline. In the primary comparison, FedAvg showed the largest point gain in worst-client unseen recall among the displayed strategies.

**Updated Phrasly version:**

> Using an equal blend, but with 75% weight given to the local score (seeds 350-359), nonhidden recall increased by 1.81 pp [1.16, 2.51] and worst-client unseen recall by 4.59 pp [1.19, 7.61], compared with local. As can be seen from Table 6, FedAvg had the greatest increase in worst-client unseen recall.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Using a separate blend with 75\% weight given to the local score (seeds 350--359), nonhidden recall increased by +1.81 pp [1.16, 2.51] and worst-client unseen recall by +4.59 pp [1.19, 7.61], compared with its own local baseline. Among the displayed primary strategies, FedAvg had the greatest point increase in worst-client unseen recall.
~~~

**Corrections and rationale:** Corrected unequal weights, separate baseline and descriptive primary ranking.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 091 — Experimental Results › Learning Strategies and Competing Detection Objectives

**Source file:** `chapter/latex/sections/results.tex` (lines 110–110)

**Location:** Experimental Results › Learning Strategies and Competing Detection Objectives, paragraph 5 of 5 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> In a post-hoc FedAvg comparison against local training, client-macro own-domain AUROC fell by .0117 and average precision by .0201. Masking was assessed separately for each ranking metric. A seed counted when federation-wide client-macro unseen recall increased by at least 3 pp but that metric’s change was zero or negative. Both metrics declined in all ten seeds and each masked the targeted gain in nine.

**Updated Phrasly version:**

> For FedAvg compared with local, client-macro mean AUROC decreased by .0117 and average precision decreased by .0201 on the own-domain data. Each ranking measure was masked separately. If the federation-wide client-macro mean unseen recall increased by 3 pp or more, but the relevant measure did not increase, the seed was considered masked. All 10 seeds had decreases for both measures, so 9 out of 10 seeds were masked.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
In a post-hoc comparison of FedAvg with local, client-macro mean AUROC decreased by .0117 and average precision decreased by .0201 on the own-domain data. Each ranking measure was assessed for masking separately. If the federation-wide client-macro mean unseen recall increased by 3 pp or more, but the relevant measure did not increase, the seed was considered masked. All 10 seeds had decreases for both measures, and each measure masked the gain in 9 out of 10 seeds.
~~~

**Corrections and rationale:** Restored post-hoc status and separate masking counts.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 092 — Experimental Results › Client and Family Heterogeneity

**Source file:** `chapter/latex/sections/results.tex` (lines 126–126)

**Location:** Experimental Results › Client and Family Heterogeneity, paragraph 1 of 4 flagged body paragraphs in this section; flagged sentences only (rest of the paragraph is not flagged by Pangram)

**Original Pangram-flagged text:**

> For each supported unseen target–family cell with CTK $C$ and pooling $P$, repair is $R=\min(\max(C,0),\max(-P,0))$, improvement beyond repair is $B=\max(C,0)-R$, and harmful exposure is $H=\min(C,0)$. Thus $C=R+B+H$.

**Updated Phrasly version:**

> Considering each unseen target and family combination with non-missing values, let CTK be $C$ and pooling be $P$. Then the amount repaired is $R = \min(\max(C, 0), \max(-P, 0))$; the additional benefit $B = \max(C, 0) - R$; and harm done $H = \min(C, 0)$. So that $C = R + B + H$.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Considering each unseen target and family combination with sufficient support, let CTK be \(C\) and pooling be \(P\). Then the amount repaired is \(R=\min(\max(C,0),\max(-P,0))\); the additional benefit \(B=\max(C,0)-R\); and harm done \(H=\min(C,0)\). Thus \(C=R+B+H\).
~~~

**Corrections and rationale:** Preserved supported cells, repair functions and identity. Completed the final sentence.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 093 — Experimental Results › Client and Family Heterogeneity

**Source file:** `chapter/latex/sections/results.tex` (lines 128–128)

**Location:** Experimental Results › Client and Family Heterogeneity, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> For example, in seed 100, Play late was the target for revmob. On that family’s federation-wide test cases, local recall was 57.67%, falling to 23.00% under FedAvg with joint absence and rising to 69.00% with peer presence. Of the 46.00 pp exposure increment, 34.67 pp restored local performance and 11.33 pp extended detection beyond it. Harm was zero in this cell. Calculating repair after averaging would let pooling gains in other cells cancel the deficit that exposure repaired here.

**Updated Phrasly version:**

> As another example, in seed 100 the target was Play late for revmob. Local recall on all test data available to that family was 57.67%, which decreased to 23.00% with FedAvg under joint absence and increased to 69.00% when peers were included. Thus 34.67 pp of the 46.00 pp increase in exposure served to recover local performance, and 11.33 pp allowed some classification of additional data. There was no harm. As discussed above, if repair were calculated relative to the value under averaging, positive effects elsewhere would offset this amount of repair due to exposure.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
As an example, in seed 100 the target was Play late for revmob. Local recall on that family's federation-wide test cases was 57.67\%, which decreased to 23.00\% with FedAvg under joint absence and increased to 69.00\% when peers were exposed. Thus 34.67 pp of the 46.00 pp recall gain from exposure served to recover local performance, and 11.33 pp extended detection beyond local performance. There was no harm in this cell. As discussed above, if repair were calculated after averaging, pooling gains in other cells would offset this amount of repair due to exposure.
~~~

**Corrections and rationale:** Restored federation-wide cases and the cell-specific interpretation of repair.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 094 — Experimental Results › Client and Family Heterogeneity

**Source file:** `chapter/latex/sections/results.tex` (lines 118–124)

**Location:** Experimental Results › Client and Family Heterogeneity, Figure 7 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> The two panels show descriptive estimates from the primary controlled-exposure setting at nominal 5% FPR. Whiskers show paired 95% BCa intervals. Family estimates use ten seeds. Target-client estimates use the seeds in which the client contributed a qualifying target assignment.

**Updated Phrasly version:**

> Both plots are for the main set of conditions, with exposure, with an expected FPR of 5%. Error bars are 95% BCa bootstrap confidence limits. There are 10 seeds per family. The number of seeds will be smaller for individual target clients, depending on how many seeds had an acceptable number of assignments to that target.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Both plots give descriptive estimates for the primary controlled-exposure setting, with a nominal FPR of 5\%. Error bars are paired 95\% BCa bootstrap confidence limits. There are 10 seeds per family. The number of seeds may be smaller for individual target clients, depending on how many seeds had a qualifying assignment to that target.
~~~

**Corrections and rationale:** Restored descriptive paired intervals and conditional client inclusion.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 095 — Experimental Results › Client and Family Heterogeneity

**Source file:** `chapter/latex/sections/results.tex` (lines 130–130)

**Location:** Experimental Results › Client and Family Heterogeneity, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Weighting cells equally within each seed and then seeds equally gave +3.55 pp repair, +9.16 pp beyond repair and −0.28 pp harm federation-wide. Rounded components need not sum exactly to +12.44 pp. Mean repair divided by mean positive exposure (repair plus improvement beyond repair) was about 28% federation-wide and 55% within domains. These shares describe unseen cells, independently of nonhidden losses.

**Updated Phrasly version:**

> Averaging equally over all cells and seeds gave a total of 3.55 pp repair and 9.16 pp further improvement, offset by 0.28 pp harm. The sum of these rounded values may differ slightly from the total increase of 12.44 pp. Overall, repair was about 28% of all positive increases due to exposure (that is, repair plus further improvement), and 55% within domain. These apply only to cells not visible locally.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Averaging equally over cells within each seed and then equally over seeds gave federation-wide estimates of +3.55 pp repair, +9.16 pp further improvement and \(-0.28\) pp harm. The sum of these rounded values may differ slightly from the total increase of +12.44 pp. Federation-wide, mean repair was about 28\% of the mean positive increase due to exposure (that is, repair plus further improvement), and 55\% within domain. These apply only to locally unseen cells, independently of nonhidden losses.
~~~

**Corrections and rationale:** Restored nested averaging, signed harm, ratio of means and independence from nonhidden losses.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 096 — Experimental Results › Client and Family Heterogeneity

**Source file:** `chapter/latex/sections/results.tex` (lines 132–132)

**Location:** Experimental Results › Client and Family Heterogeneity, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> For the prospective 32-family extension, the average effect was +6.51 pp, with a standard deviation across families of 7.49 pp. For 23 families the absolute point estimate was at least 3 pp, including contrasts in either direction. The analysis characterized novelty by comparing each focal family’s peer fit vector of feature prevalences with the target’s nonhidden named-family centroids, requiring at least 20 fit rows per comparison family. There was a positive correlation between Euclidean distance to the nearest known-family centroid and CTK (Spearman ρ = .408, 95% interval [.088, .662]). This was less pronounced for the 27 families common to all fresh seeds (ρ = .294, 95% interval [−.076, .589]). These exploratory percentile intervals resample families. The association does not establish a mechanism.

**Updated Phrasly version:**

> Over the 32 families of the prospective data, the mean increase due to exposure was 6.51 pp (SD 7.49 pp). 23 families had a point estimate of 3 pp or more, in either direction. Each family was assigned a degree of novelty, based on the Euclidean distance between its vector of proportions of features, fitted on peers only, and the centroids of all named families (nonhidden) for the target. Comparison with at least 20 fitted families was required. Distance from the closest centroid was significantly positively correlated with CTK (Spearman's ρ .408, 95% CI .088 to .662), although the relationship was weaker (ρ .294, 95% CI −.076 to .589) for the 27 families appearing in all fresh seeds. In this case the bootstrap resamples families. There is no suggestion of why greater distance should imply greater CTK.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Over the 32 families of the prospective data, the mean increase due to exposure was +6.51 pp (SD 7.49 pp). 23 families had an absolute point estimate of 3 pp or more, in either direction. Each family was assigned a degree of novelty, based on the Euclidean distance between its vector of feature prevalences, fitted on peers only, and the centroids of all named families (nonhidden) for the target. At least 20 fit rows per comparison family were required. Distance from the closest centroid was positively correlated with CTK (Spearman's \(\rho = .408\), 95\% CI .088 to .662), although the relationship was weaker (\(\rho = .294\), 95\% CI \(-.076\) to .589) for the 27 families appearing in all fresh seeds. For these exploratory percentile intervals the bootstrap resamples families. The association does not establish a mechanism.
~~~

**Corrections and rationale:** Restored absolute contrasts, 20 rows per comparison family, exploratory percentile intervals and noncausal interpretation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 097 — Experimental Results › Exact Peer Exposure Dose

**Source file:** `chapter/latex/sections/results.tex` (lines 136–136)

**Location:** Experimental Results › Exact Peer Exposure Dose, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Figure 8 compares federation-wide family-macro recall with zero exposure. All realized doses matched their assignments across 70 primary and 77 replication seed–family pairs. Zero dose reproduced joint absence.

**Updated Phrasly version:**

> Figure 8 shows family-macro averaged recall over all families in the federation, compared with no exposure. For all 70 primary and 77 replication seeds and families, the actual dose received was as intended. A dose of zero corresponds to joint absence.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Figure~\ref{fig:dose} shows federation-wide family-macro recall, compared with no exposure. For all 70 primary and 77 replication seed--family pairs, the actual dose received was as intended. A dose of zero corresponds to joint absence.
~~~

**Corrections and rationale:** Restored federation-wide family macro, seed--family unit and figure link.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 098 — Experimental Results › Exact Peer Exposure Dose

**Source file:** `chapter/latex/sections/results.tex` (lines 138–144)

**Location:** Experimental Results › Exact Peer Exposure Dose, Figure 8 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Effects are relative to zero exposure. The prospective study gives equal weight to eligible family pairs within each seed, with the two family sets pooled at nominal 5% FPR. Dose counts examples per assigned family summed over peers. Whiskers show paired 95% BCa intervals.

**Updated Phrasly version:**

> All values are differences from no exposure. For the prospective data, all eligible pairs of target and other family are given equal weight within seed. Both sets of target families are combined, with an expected FPR of 5%. Dose is the total number of examples from all peers assigned to each family. Error bars are 95% BCa bootstrap confidence limits.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All values are differences from no exposure. For the prospective data, all eligible target--family pairs are given equal weight within seed. Both sets of target families are combined, with an assumed nominal FPR of 5\%. Dose is the total number of examples per assigned family summed over peers. Error bars are paired 95\% BCa bootstrap confidence limits.
~~~

**Corrections and rationale:** Restored target--family weighting, nominal rate and paired intervals.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 099 — Experimental Results › Exact Peer Exposure Dose

**Source file:** `chapter/latex/sections/results.tex` (lines 146–146)

**Location:** Experimental Results › Exact Peer Exposure Dose, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> At 10, 25, 50 and 100 examples, FedAvg gained +2.92 pp [2.31, 3.64], +4.90 pp [3.87, 5.89], +7.83 pp [5.81, 9.39] and +12.48 pp [10.14, 14.91], respectively. Ten examples improved recall in every seed, yet the interval crossed the 3 pp practical benchmark. Directional consistency alone cannot establish practical magnitude.

**Updated Phrasly version:**

> With 10, 25, 50 and 100 examples, the corresponding increases for FedAvg were +2.92 pp [2.31, 3.64], +4.90 pp [3.87, 5.89], +7.83 pp [5.81, 9.39] and +12.48 pp [10.14, 14.91]. All seeds showed an increase with 10 examples, although the 95% CI included values below 3 pp. Hence, this result only indicates direction.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
With 10, 25, 50 and 100 examples, the corresponding increases for FedAvg were +2.92 pp [2.31, 3.64], +4.90 pp [3.87, 5.89], +7.83 pp [5.81, 9.39] and +12.48 pp [10.14, 14.91]. All seeds showed an increase with 10 examples, although the 95\% CI crossed the 3 pp practical benchmark. Hence, consistency in direction alone cannot establish practical magnitude.
~~~

**Corrections and rationale:** The interval spans the practical threshold. Direction alone cannot establish magnitude.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 100 — Experimental Results › Exact Peer Exposure Dose

**Source file:** `chapter/latex/sections/results.tex` (lines 148–148)

**Location:** Experimental Results › Exact Peer Exposure Dose, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> At 200, FedAvg reached +14.49 pp [11.26, 17.57] and centralized training +17.95 pp [15.09, 20.26]. Exploratory increments from 100 to 200 were +2.01 pp [−0.06, 4.06] and +4.61 pp [1.62, 7.21], respectively. The final FedAvg interval allows a small decline or further improvement, leaving saturation unresolved.

**Updated Phrasly version:**

> FedAvg increased by +14.49 pp [11.26, 17.57] with 200 examples, compared to +17.95 pp [15.09, 20.26] for centralized. The increases from 100 to 200 examples were therefore only +2.01 pp [−0.06, 4.06] and +4.61 pp [1.62, 7.21], respectively. Thus, for FedAvg, a modest decrease or continued increase up to 200 examples could not be excluded.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
FedAvg increased by +14.49 pp [11.26, 17.57] with 200 examples, compared to +17.95 pp [15.09, 20.26] for centralized. The exploratory increments from 100 to 200 examples were +2.01 pp [\(-0.06\), 4.06] and +4.61 pp [1.62, 7.21], respectively. Thus, for FedAvg, a modest decrease or continued increase up to 200 examples could not be excluded, leaving saturation unresolved.
~~~

**Corrections and rationale:** Restored exploratory status and unresolved saturation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 101 — Experimental Results › Exact Peer Exposure Dose

**Source file:** `chapter/latex/sections/results.tex` (lines 150–150)

**Location:** Experimental Results › Exact Peer Exposure Dose, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> At 200 examples, FedAvg gains ranged from +50.80 pp for revmob and +34.96 pp for leadbolt to −0.78 pp for dowgin. The rising average establishes neither a universal minimum dose nor monotonic gains for individual families.

**Updated Phrasly version:**

> The increases with 200 examples varied widely by family, from +50.80 pp (revmob) and +34.96 pp (leadbolt) down to −0.78 pp (dowgin). On average there was an increase with dose, but this does not imply either a minimum effective number of examples or continued increase for all families.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
The FedAvg changes with 200 examples varied widely by family, from +50.80 pp (revmob) and +34.96 pp (leadbolt) down to \(-0.78\) pp (dowgin). On average there was an increase with dose, but this does not imply either a minimum effective number of examples or continued increase for all families.
~~~

**Corrections and rationale:** Identified learner for heterogeneous changes.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 102 — Experimental Results › Sensitivity to Feature Representation

**Source file:** `chapter/latex/sections/results.tex` (lines 154–154)

**Location:** Experimental Results › Sensitivity to Feature Representation, paragraph 1 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Table 7 compares FedAvg CTK on the same aligned applications. The priority group (hiddad, gappusin and revmob) showed weak full-exposure performance across learners with LAMDA. The contrast group (leadbolt, airpush and dowgin) generally performed better. The study treated adwo separately because its deficit was specific to the original neural model. No aligned seed supported frmy. Each group weights supported families equally within seed.

**Updated Phrasly version:**

> Table 7 gives the corresponding results for CTK, again restricted to aligned applications. None of the learners was very effective at detecting any of hiddad, gappusin or revmob when given all information available. The other contrast families, leadbolt, airpush and dowgin, were detected rather more successfully by most learners. As only the original NN fared badly for adwo, it was considered separately. None of the 10 aligned seeds could detect frmy. As before, all detectable families were given equal weight for each seed.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Table~\ref{tab:representation-effects} gives the corresponding results for FedAvg CTK, again restricted to aligned applications. None of the learners was very effective at detecting the priority families hiddad, gappusin or revmob under full exposure with LAMDA. The contrast families, leadbolt, airpush and dowgin, were detected rather more successfully by most learners. As only the original neural model fared badly for adwo, it was considered separately. No aligned seed supported frmy. As before, supported families within each group were given equal weight for each seed.
~~~

**Corrections and rationale:** Restored FedAvg scope and full-exposure LAMDA grouping. Lack of support differs from detection failure. Distinguished the two groups.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 103 — Experimental Results › Sensitivity to Feature Representation

**Source file:** `chapter/latex/sections/results.tex` (lines 181–181)

**Location:** Experimental Results › Sensitivity to Feature Representation, paragraph 2 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Call graphs enlarged federation-wide CTK by +9.03 pp for priority and +16.06 pp for contrast families. Report-derived features reduced it in both groups. A larger CTK can reflect poorer absent-arm detection as well as better peer-present detection. Absolute recall can even move in opposite directions across scopes. With centralized training, call graphs changed contrast-group full-exposure recall by +7.65 pp [4.28, 10.32] federation-wide and −6.88 pp [−10.75, −1.74] within domains.

**Updated Phrasly version:**

> Overall, call graphs increased full-exposure CTK by +9.03 pp for the priority families and +16.06 pp for the contrast families; report features decreased CTK. An increase in CTK may be due either to improved detection of peers or worse performance against the absent arm. Accordingly, full-exposure recall may increase or decrease when moving from own-domain to federation-wide. For centralized learning, the change in full-exposure recall for the contrast families due to call graphs was +7.65 pp [4.28, 10.32] federation-wide but −6.88 pp [−10.75, −1.74] own-domain.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Call graphs increased federation-wide CTK by +9.03 pp for the priority families and +16.06 pp for the contrast families; report features decreased CTK. An increase in CTK may be due either to improved peer-present detection or worse absent-arm performance. Accordingly, full-exposure recall may change in opposite directions across evaluation scopes. For centralized learning, the change in full-exposure recall for the contrast families due to call graphs was +7.65 pp [4.28, 10.32] federation-wide but \(-6.88\) pp [\(-10.75\), \(-1.74\)] own-domain.
~~~

**Corrections and rationale:** Distinguished incremental CTK from full-exposure recall and cross-scope changes.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 104 — Experimental Results › Sensitivity to Feature Representation

**Source file:** `chapter/latex/sections/results.tex` (lines 156–179)

**Location:** Experimental Results › Sensitivity to Feature Representation, Table 7 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> Values are paired differences between CTK contrasts at nominal 5% FPR. Own-domain priority summaries use nine matched seeds because that group had no qualifying own-domain pair in seed 338. All other columns use ten. The group-level CTK intervals are exploratory.

**Updated Phrasly version:**

> All values are paired differences of contrasts, evaluated at 5% FPR. There were only 9 seeds with at least 1 pair for the priority families own-domain, namely excluding seed 338. The remaining columns all include 10 seeds. As these extend over several families, these CIs should be regarded as exploratory.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All values are paired differences of CTK contrasts, evaluated at nominal 5\% FPR. There were only 9 seeds with at least 1 qualifying own-domain pair for the priority families, namely excluding seed 338. The remaining columns all include 10 seeds. These group-level CTK intervals should be regarded as exploratory.
~~~

**Corrections and rationale:** Specified paired CTK differences, support and exploratory scope.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 105 — Experimental Results › Sensitivity to Feature Representation

**Source file:** `chapter/latex/sections/results.tex` (lines 183–183)

**Location:** Experimental Results › Sensitivity to Feature Representation, paragraph 3 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Retrospective equal-FPR interpolation yielded corresponding federation-wide contrast-group FedAvg CTK differences versus LAMDA of +16.42 pp [11.93, 21.94] for call graphs, +0.32 pp [−1.07, 1.18] for McNdroid static and −5.59 pp [−9.22, −2.37] for reports. Mean client-macro test FPR across seeds and both FedAvg exposure arms ranged from 5.13% to 5.27% across representations. Several centralized runs exceeded the aggregate tolerance, with Anzhi above 13% in each flagged representation run.

**Updated Phrasly version:**

> Interpolating to equal FPR retrospectively, the corresponding differences of contrast-group CTK (federation-wide) of FedAvg against LAMDA were +16.42 pp [11.93, 21.94] (call graphs), +0.32 pp [−1.07, 1.18] (McNdroid wide-static) and −5.59 pp [−9.22, −2.37] (reports). Overall test FPR (client-macro average) was between 5.13% and 5.27%, averaged over all 10 seeds and 2 exposure levels for FedAvg. A number of centralized models exceeded the desired overall rate, including Anzhi, which was over 13% for each applicable representation.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Interpolating to equal FPR retrospectively, the corresponding differences of contrast-group CTK (federation-wide) of FedAvg against LAMDA were +16.42 pp [11.93, 21.94] (call graphs), +0.32 pp [\(-1.07\), 1.18] (McNdroid static) and \(-5.59\) pp [\(-9.22\), \(-2.37\)] (reports). Overall test FPR (client-macro average) was between 5.13\% and 5.27\%, averaged over all 10 seeds and 2 exposure levels for FedAvg. A number of centralized models exceeded the aggregate tolerance, with Anzhi over 13\% in each flagged representation run.
~~~

**Corrections and rationale:** Corrected McNdroid track and distinguished aggregate tolerance from client FPR.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 106 — Experimental Results › Chronological Evaluation

**Source file:** `chapter/latex/sections/results.tex` (lines 220–226)

**Location:** Experimental Results › Chronological Evaluation, Figure 9 note (prose sentences after the 'Note.' label)

**Original Pangram-flagged text:**

> The timeline shows the executed chronological windows. The grouped randomized references use the same eligible source population and target assignments within each representation. All comparisons are post-hoc diagnostics at nominal 5% FPR. Whiskers show paired 95% BCa intervals.

**Updated Phrasly version:**

> Figure shows the time periods used. For each representation, the grouped randomized comparisons therefore all refer to the same set of potential source applications and the same target applications. All results are retrospective, evaluated at 5% FPR. Whiskers denote 95% BCa CI of paired differences.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
The figure shows the time periods used. For each representation, the grouped randomized comparisons therefore all refer to the same set of potential source applications and the same target assignments. All results are post-hoc diagnostics, evaluated at nominal 5\% FPR. Whiskers denote 95\% BCa CI of paired differences.
~~~

**Corrections and rationale:** Restored fixed target assignments, post-hoc scope and nominal rate.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 107 — Experimental Results › Chronological Evaluation

**Source file:** `chapter/latex/sections/results.tex` (lines 230–230)

**Location:** Experimental Results › Chronological Evaluation, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> For all ten seeds, wide-static FedAvg retained a positive exposure contrast on these rows. The federation-wide gain was +13.94 pp, and +22.13 pp [18.91, 25.49] within its own domain. In both tracks, the federation-wide exposure contrast was less under a chronological split than under a grouped random split. For permissions this was a paired decrease of −3.69 pp [−5.64, −1.61], and −10.74 pp [−16.19, −5.80] for wide static. Changing the split strategy also changes family support and test membership.

**Updated Phrasly version:**

> All 10 seeds had a positive exposure contrast for wide-static. The mean increase over the whole federation was +13.94 pp, rising to +22.13 pp [18.91, 25.49] for the own-domain data. As expected, the corresponding exposure contrasts over the whole federation were smaller using a chronological split. The reductions, relative to grouped randomization, were −3.69 pp [−5.64, −1.61] (permissions) and −10.74 pp [−16.19, −5.80] (wide-static). Obvious changes in the families contributing to the mean and in the test set would also be expected.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All 10 seeds had a positive exposure contrast for chronological wide-static FedAvg. The mean increase over the whole federation was +13.94 pp, rising to +22.13 pp [18.91, 25.49] for the own-domain data. In both tracks, the corresponding exposure contrasts over the whole federation were smaller using a chronological split. The paired reductions, relative to grouped randomization, were \(-3.69\) pp [\(-5.64\), \(-1.61\)] (permissions) and \(-10.74\) pp [\(-16.19\), \(-5.80\)] (wide-static). Changing the split strategy also changes family support and test membership.
~~~

**Corrections and rationale:** Restored chronological learner, paired reductions and changing test populations.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 108 — Experimental Results › Chronological Evaluation

**Source file:** `chapter/latex/sections/results.tex` (lines 232–232)

**Location:** Experimental Results › Chronological Evaluation, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Wide-static chronological CTK exceeded permissions by +17.75 pp [14.48, 21.75] federation-wide at common nominal FPR. Peer-present mean and mean worst-client FPR were 6.95% and 9.36% for wide static versus 5.12% and 8.94% for permissions. Within wide static, peer presence changed mean FPR by −0.54 pp [−1.48, 0.80] versus joint absence. The comparison across representations therefore does not establish superiority at matched realized FPR.

**Updated Phrasly version:**

> Wide-static chronological CTK was higher than permissions by +17.75 pp [14.48, 21.75] federation-wide, at the specified nominal FPR. The mean and mean-worst-client realized FPRs were 6.95% and 9.36%, respectively, for wide-static compared to 5.12% and 8.94% for permissions. For wide-static, peer presence reduced the mean FPR by −0.54 pp [−1.48, 0.80] relative to absence from all peers. There was thus no clear advantage of one representation over the other, once realized FPR was taken into account.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Wide-static chronological CTK was higher than permissions by +17.75 pp [14.48, 21.75] federation-wide, at the specified nominal FPR. The peer-present mean and mean worst-client realized FPRs were 6.95\% and 9.36\%, respectively, for wide-static compared to 5.12\% and 8.94\% for permissions. For wide-static, peer presence changed the mean FPR by \(-0.54\) pp [\(-1.48\), 0.80] relative to joint absence. The comparison across representations therefore does not establish superiority at matched realized FPR.
~~~

**Corrections and rationale:** Restored peer-present scope, inconclusive mean FPR change and absence of a matched-rate comparison.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 109 — Experimental Results › Robustness Across Study Conditions

**Source file:** `chapter/latex/sections/results.tex` (lines 236–236)

**Location:** Experimental Results › Robustness Across Study Conditions, paragraph 1 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The original FedAvg federation-wide CTK contrast depended on the nominal FPR. At 1% it was +7.85 pp [3.90, 12.87] and at 10% it was +13.78 pp [11.67, 17.01]; alternate partition salts gave between +11.20 and +12.90 pp at 5%. The first-candidate partition diagnostic yielded +12.67 pp [9.51, 15.59], a paired shift of +0.72 pp [−0.66, 2.07] from the support-selected partition. The interval includes zero. In the separate identity-cluster sensitivity, nine of ten within-seed percentile intervals for micro-pooled exposure excluded zero. The interval for seed 102 crossed zero. This check asks whether related test applications account for the observed within-seed pattern, leaving variation from refitting outside its scope.

**Updated Phrasly version:**

> For the original FedAvg, the difference in federation-wide CTK varied with the chosen nominal FPR. It was +7.85 pp [3.90, 12.87] with 1% nominal FPR, increasing to +13.78 pp [11.67, 17.01] for 10%; using other salts to define partitions, the difference was +11.20 to +12.90 pp for 5% nominal FPR. Using the first candidate as diagnostic, the difference was +12.67 pp [9.51, 15.59], that is, +0.72 pp [−0.66, 2.07] higher than with the partition selected on the support. As this CI contains 0, this could be due to chance. All but one seed (102) had micro-pooled percentile CIs excluding 0 in the analysis varying the identity clusters. Thus this analysis only addresses whether other tests from the same families may explain the within-seed differences, and not other effects of re-estimation.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
For the original FedAvg, the difference in federation-wide CTK varied with the chosen nominal FPR. It was +7.85 pp [3.90, 12.87] with 1\% nominal FPR, increasing to +13.78 pp [11.67, 17.01] for 10\%; using other salts to define partitions, the difference was +11.20 to +12.90 pp for 5\% nominal FPR. Using the first candidate as a diagnostic, the difference was +12.67 pp [9.51, 15.59], a paired shift of +0.72 pp [\(-0.66\), 2.07] from the support-selected partition. The CI includes zero. All but one of the ten seeds had micro-pooled percentile CIs excluding 0 in the identity-cluster sensitivity. The interval for seed 102 crossed zero. This check asks whether related test applications account for the observed within-seed pattern, leaving variation from refitting outside its scope.
~~~

**Corrections and rationale:** Restored paired partition contrast and identity-cluster interpretation. Seed 102 crossed zero.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 110 — Experimental Results › Robustness Across Study Conditions

**Source file:** `chapter/latex/sections/results.tex` (lines 238–238)

**Location:** Experimental Results › Robustness Across Study Conditions, paragraph 2 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Positive effects continued under lower training budgets, tighter or looser family support, and package-only grouping. The linear FedAvg sensitivity showed +9.37 pp [7.54, 10.97], and the centralized gradient-boosted trees gave +10.18 pp [7.59, 13.70]. The original replication-family-set based FedAvg estimate was lower at +5.08 pp [2.28, 7.10]. Under micro pooling, deduplicating the primary test lowered the estimate from +6.58 to +5.40 pp [3.67, 7.00], whereas eliminating the most prevalent test families raised it to +14.02 pp [10.99, 18.07]. Hence the weight attached to common families strongly affects these measures, and so both cell-balanced and volume-weighted outcomes are reported.

**Updated Phrasly version:**

> There were also positive differences with less training data, wider and narrower families defining support, and pooling by package. Using linear FedAvg, the difference was +9.37 pp [7.54, 10.97]; using a centralized GBM, +10.18 pp [7.59, 13.70]. The difference was smaller using all tests from the original replications to define families, +5.08 pp [2.28, 7.10]. When micro-pooling, removing duplicate instances of the most frequent test decreased the difference to +5.40 pp from +6.58 pp [3.67, 7.00], while removing all instances from the most frequent test or tests increased it to +14.02 pp [10.99, 18.07]. It is therefore important how much weight is given to frequently occurring families, motivating reporting results both cell-balanced and weighted by total number.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
There were also positive differences with less training data, looser and tighter family support, and package-only grouping. Using linear FedAvg, the difference was +9.37 pp [7.54, 10.97]; using centralized gradient-boosted trees, +10.18 pp [7.59, 13.70]. The difference was smaller using FedAvg on the original replication family set, +5.08 pp [2.28, 7.10]. When micro-pooling, deduplicating the primary test decreased the difference from +6.58 to +5.40 pp [3.67, 7.00], while removing the most prevalent test families increased it to +14.02 pp [10.99, 18.07]. It is therefore important how much weight is given to frequently occurring families, motivating reporting results both cell-balanced and weighted by total number.
~~~

**Corrections and rationale:** Restored support rules, replication set, deduplication scope and interval attachment.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 111 — Experimental Results › Robustness Across Study Conditions

**Source file:** `chapter/latex/sections/results.tex` (lines 240–240)

**Location:** Experimental Results › Robustness Across Study Conditions, paragraph 3 of 3 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Exposure accounted for most of the primary mean gain (RQ1), but family and client responses ranged from repair to substantial gains beyond local performance (RQ2). Personalization changed the cost to nonhidden detection (RQ3). Positive results survived several changes of learner and partition, yet the direction depended on representation under chronological evaluation (RQ4).

**Updated Phrasly version:**

> Most of the increase in mean CTK was attributable to increased exposure (RQ1), although there was wide variation by family and client, from degradation to large increases compared to local models (RQ2). There was a trade-off in FPR for non-hidden applications (RQ3). All variations tested used more sophisticated learners or different partitions, although results were inconsistent with respect to representation when evaluated chronologically (RQ4).

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Most of the primary mean collaboration gain was attributable to increased exposure (RQ1), although there was wide variation by family and client, from degradation and repair to large increases compared to local models (RQ2). Personalization changed the cost to nonhidden detection (RQ3). Positive results survived several changes of learner and partition, yet the direction depended on representation under chronological evaluation (RQ4).
~~~

**Corrections and rationale:** Restored total gain as denominator, personalization outcome and chronological direction.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 112 — Discussion and Practical Implications

**Source file:** `chapter/latex/sections/discussion.tex` (lines 4–4)

**Location:** Discussion and Practical Implications, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> A local comparison answers whether collaboration improved detection. The absent-everywhere arm changes what can be learned from that answer. In the federation-wide analysis, the large exposure increment accompanied uncertain pooling. Within clients’ own domains, much of the increment was needed just to recover the performance lost under joint absence. A small net gain can therefore conceal substantial sensitivity to which threats peers have seen.

**Updated Phrasly version:**

> This arm provides a baseline for assessing the benefit, if any, of pooling. Including the absent-everywhere case affects interpretation of the size of any such benefit. Although there was a large increase in exposure in the federation-wide results, there was considerable uncertainty about the amount pooled. At the individual client level, a large fraction of this additional exposure served only to make up for decreased CTK when absent from all peers. Hence even a modest overall benefit may mask large variability depending on peers' exposures.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Local training provides a baseline for assessing the benefit, if any, of collaboration. Including the absent-everywhere case affects interpretation of the size of any such benefit. Although there was a large recall gain from exposure in the federation-wide results, there was considerable uncertainty about the pooling gain. Within clients' own domains, a large fraction of this exposure gain served only to make up for decreased recall under joint absence. Hence even a modest overall benefit may mask large variability depending on peers' exposures.
~~~

**Corrections and rationale:** Restored local baseline, pooling uncertainty and own-domain repair.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 113 — Discussion and Practical Implications › Interpreting Evidence of Family-Specific Benefit

**Source file:** `chapter/latex/sections/discussion.tex` (lines 8–8)

**Location:** Discussion and Practical Implications › Interpreting Evidence of Family-Specific Benefit, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The budget-matched comparison rules out an increase in training volume between exposure arms. Permutation asks whether arbitrary groups of comparable size yield similar gains. The wrong-family placebo asks whether coherent but unrelated malware would suffice. Neither reproduced the primary pattern. Matching replacement slots by client and class preserved gains in both family sets. Comparing at a common empirical FPR also preserved the exposure signal. Together these findings support family specificity while leaving feature composition, optimization and threshold selection as possible pathways.

**Updated Phrasly version:**

> As described above, this ensures equal amounts of training data. Random permutations test whether any set of clients of the appropriate sizes would lead to a similar increase. Inclusion of an equal number of tests from other, but internally consistent, families tests whether any related set of malware would be beneficial. Neither led to increases similar to the primary analysis. As expected, filling the vacant slots with tests from the same clients and classes led to increases for both definitions of families. Similarly, comparing models at a common achieved FPR led to an increase with exposure. It is therefore likely that properties specific to the true families are important, although this could operate via features learned, the optimization path taken, or choice of cut-off.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Matching budgets ensures equal amounts of training data across exposure arms. Random permutations test whether arbitrary groups of examples of the appropriate sizes would lead to a similar increase. The wrong-family placebo tests whether an internally consistent but unrelated set of malware would be beneficial. Neither led to increases similar to the primary analysis. Filling the vacant slots with training examples from the same clients and classes led to increases for both family sets. Similarly, comparing models at a common achieved FPR led to an increase with exposure. It is therefore likely that properties specific to the true families are important, although this could operate via features learned, the optimization path taken, or choice of cut-off.
~~~

**Corrections and rationale:** Restored matched training budgets, shuffled family labels and unrelated-family training control.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 114 — Discussion and Practical Implications › Interpreting Evidence of Family-Specific Benefit

**Source file:** `chapter/latex/sections/discussion.tex` (lines 10–10)

**Location:** Discussion and Practical Implications › Interpreting Evidence of Family-Specific Benefit, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The signs of the two contrasts help interpret individual families. Positive CTK and pooling reinforce one another for airpush and leadbolt. Positive CTK against negative pooling first repairs a deficit. For revmob it also raises recall above local performance, whereas for hiddad the repair remains incomplete. Near-zero CTK with positive pooling, as for dowgin, points to gains already available under joint absence. Its focal comparison shows why the other exclusions matter. Negative CTK indicates worse detection with relevant exposure at the evaluated operating point, even if positive pooling offsets the loss. These patterns require uncertainty intervals, support counts, total gain and a practical margin before they can inform a decision.

**Updated Phrasly version:**

> All of these contrasts are useful when interpreting results for particular families. Both positive CTK and pooling would be expected to increase recall for airpush and leadbolt. If CTK is positive and pooling negative, the obvious effect is to recover lost recall. With revmob this results in recall greater than local, but with hiddad some loss remains. CTK close to zero, with positive pooling, suggests that some improvement could be achieved even with all relevant families absent, as with dowgin; the appropriate focal contrasts make clear the effect of excluding the other families. Finally, negative CTK implies inferior ability to detect relevant families at the chosen threshold. This may be more than cancelled by pooling. In all instances, it would be desirable to have confidence intervals, the number of supporting tests and total improvement, and some margin of safety.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All of these contrasts are useful when interpreting results for particular families. Both positive CTK and pooling increased recall for airpush and leadbolt. If CTK is positive and pooling negative, the obvious effect is to recover lost recall. With revmob this results in recall greater than local, but with hiddad some loss remains. CTK close to zero, with positive pooling, suggests that some improvement could be achieved even with all relevant families absent, as with dowgin; the appropriate focal contrasts make clear the effect of excluding the other families. Finally, negative CTK implies inferior ability to detect relevant families at the chosen threshold. This may be more than cancelled by pooling. In all instances, it would be desirable to have confidence intervals, support counts, total gain and a practical margin.
~~~

**Corrections and rationale:** Distinguished observed gains and practical decision criteria.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 115 — Discussion and Practical Implications › Choosing Operating Outcomes for Clients

**Source file:** `chapter/latex/sections/discussion.tex` (lines 14–14)

**Location:** Discussion and Practical Implications › Choosing Operating Outcomes for Clients, paragraph 1 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Federation-wide testing asks whether the detector covers the assigned families wherever they occur. A client screening its own stream also needs local test support. A large estimate from a few eligible assignments warrants caution, especially when a market contributes few qualifying seeds. Reporting the minimum across clients alongside the outcome for the initially weakest client distinguishes changes in the performance floor from improvements for a particular participant.

**Updated Phrasly version:**

> It is also desirable to know if a detector is effective against all members of the relevant families, wherever found. Clients will of course wish to know how well it performs on their own data. Appropriate caution is needed if there are only a small number of supporting tests, for example very few seeds from one market. It is therefore helpful to report the worst of all clients, in addition to the original worst. This shows to what extent the overall worst result has changed compared with improvement for one particular client.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Federation-wide testing asks how well a detector covers the assigned families, wherever found. Clients will of course wish to know how well it performs on their own data. Appropriate caution is needed if there are few eligible target assignments, for example very few seeds from one market. It is therefore helpful to report the minimum across clients, in addition to the result for the locally weakest client. This shows to what extent the overall worst result has changed compared with improvement for one particular client.
~~~

**Corrections and rationale:** Clarified federation-wide evaluation, sparse assignments and anchored client.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 116 — Discussion and Practical Implications › Choosing Operating Outcomes for Clients

**Source file:** `chapter/latex/sections/discussion.tex` (lines 16–16)

**Location:** Discussion and Practical Implications › Choosing Operating Outcomes for Clients, paragraph 2 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The FedAvg results illustrate the risk of selecting a learner on unseen recall alone. Nonhidden cases can dominate the local malware stream, so a modest decline on those cases can outweigh a large gain on a small subgroup. The net cost depends on the mix of threats and the penalties for missed detections and false alarms. Even with similar mean realized FPRs, clients screening different volumes of benign applications can face very different alert burdens.

**Updated Phrasly version:**

> As discussed earlier, choosing based on mean recall over all unobserved families could be very misleading. Most local data may be nonhidden, so even a small decrease in recall could exceed the improvement achieved on other, much smaller, numbers of families. The trade-off would depend on the relative numbers of each type of threat and the relative costs of failure to detect and false positives. Clients would expect widely varying numbers of false alarms, depending on the number of benign programs screened, even if their mean realized FPRs were comparable.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
As the FedAvg results illustrate, choosing a learner based on mean recall over all unobserved families could be very misleading. Most local malware may be nonhidden, so even a small decrease in recall could exceed the improvement achieved on a much smaller subgroup. The trade-off would depend on the relative numbers of each type of threat and the relative costs of failure to detect and false positives. Clients would expect widely varying numbers of false alarms, depending on the number of benign programs screened, even if their mean realized FPRs were comparable.
~~~

**Corrections and rationale:** Clarified FedAvg, malware denominator and subgroup size.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 117 — Discussion and Practical Implications › Choosing Operating Outcomes for Clients

**Source file:** `chapter/latex/sections/discussion.tex` (lines 18–18)

**Location:** Discussion and Practical Implications › Choosing Operating Outcomes for Clients, paragraph 3 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> FedProx limited the nonhidden loss, and equal-weight blending improved nonhidden recall relative to local training. FedAvg delivered the largest point gain in minimum recall among the primary strategies. A client concerned with retaining local performance could therefore evaluate blending alongside parameter adaptation, setting tolerances on development data and checking both overall and nonhidden recall, targeted coverage and client FPR on later applications. The preferred strategy depends on which losses the client can tolerate.

**Updated Phrasly version:**

> As expected, loss on nonhidden families was reduced using FedProx. All blends with equal weights gave higher recall on nonhidden families than local. The best improvement in minimum recall over local was achieved with FedAvg. Hence a client wishing not to sacrifice too much local performance might wish to try blends as well as FedProx. It would set acceptable levels of degradation on its development sets, and examine overall and nonhidden recall, the recall on target families and its realized FPR on subsequent test data. Obvious choices would then depend on acceptable trade-offs.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Loss on nonhidden families was reduced using FedProx. The equal-weight blend gave higher recall on nonhidden families than local. The largest point improvement in minimum recall over local was achieved with FedAvg among the primary strategies. Hence a client wishing not to sacrifice too much local performance might wish to try blends alongside parameter adaptation. It would set acceptable levels of degradation on its development sets, and examine overall and nonhidden recall, the recall on target families and its realized FPR on subsequent test data. Obvious choices would then depend on acceptable trade-offs.
~~~

**Corrections and rationale:** Restricted blend and minimum comparisons to the observed primary strategies.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 118 — Discussion and Practical Implications › Choosing Operating Outcomes for Clients

**Source file:** `chapter/latex/sections/discussion.tex` (lines 20–20)

**Location:** Discussion and Practical Implications › Choosing Operating Outcomes for Clients, paragraph 4 of 4 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> A useful reporting sequence starts with absolute local and collaborative recall on the same cases. Next, the absent-everywhere result shows how much performance the client would retain without relevant peer examples. Finally, the nonhidden and overall results indicate whether that improvement reaches the broader screening task. Ranking metrics can still be informative when a threshold changes, but a small subgroup contributes relatively few observations to those summaries. In this study, relying on ranking alone would have obscured gains large enough to meet the practical benchmark in most seeds.

**Updated Phrasly version:**

> It seems sensible to report first local and federated recall on common tests. The result with all relevant families absent would then indicate the level of performance achievable with no contribution from other clients' relevant data. Nonhidden and overall recall would then show whether this extended to other programs. Ranking statistics may be helpful if an optimal threshold were chosen. However, the number of relevant programs would usually be small, so there would be little data to define these. As described above, none would have indicated an improvement exceeding the desired level, for the majority of seeds.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
It seems sensible to report first absolute local and federated recall on common tests. The result with all relevant families absent would then indicate the level of performance achievable with no contribution from other clients' relevant data. Nonhidden and overall recall would then show whether this extended to other programs. Ranking statistics may be helpful when the threshold changes, but a small subgroup contributes relatively few observations to those summaries. In this study, relying on ranking alone would have obscured gains large enough to meet the practical benchmark in most seeds.
~~~

**Corrections and rationale:** Restored threshold changes and limited subgroup contribution. Ranking masked targeted gains at or above the benchmark.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 119 — Discussion and Practical Implications › Using the Framework Under Drift

**Source file:** `chapter/latex/sections/discussion.tex` (lines 24–24)

**Location:** Discussion and Practical Implications › Using the Framework Under Drift, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The negative chronological permission contrast warrants attention even though pooling left a small positive total. Unrelated applications may share the same ten permissions, and shifts in the mix of such applications could alter score distributions near threshold. These are possible explanations. The positive own-domain contrast concerns a different subset of cases, while wide static features yield a larger exposure contrast at a higher realized false-positive rate.

**Updated Phrasly version:**

> It is interesting that the chronological permission contrast was negative, given the small positive total improvement due to pooling. Many programs, with no relationship to each other, may contain the same set of 10 permissions. Variation in the number of such programs screened could change the distribution of scores around the cut-off. Alternatively, other aspects of these programs may differ. The own-domain contrast, which was positive, applies to a quite different set of programs. The static contrast is greater, but with higher realized FPR.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
It is interesting that the federation-wide chronological permission contrast was negative, given the small positive total improvement after pooling. Many programs, with no relationship to each other, may contain the same set of 10 permissions. Variation in the mix of such programs screened could change the distribution of scores around the cut-off. This is a possible explanation. The own-domain contrast, which was positive, applies to a quite different set of programs. The wide-static exposure contrast is greater, but with higher realized FPR.
~~~

**Corrections and rationale:** Identified the negative federation-wide result, hypothetical composition shift and wide-static comparator.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 120 — Discussion and Practical Implications › Using the Framework Under Drift

**Source file:** `chapter/latex/sections/discussion.tex` (lines 26–26)

**Location:** Discussion and Practical Implications › Using the Framework Under Drift, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Partner selection should therefore consider which families a peer covers, how well the chosen features distinguish them and whether the benefit persists over time. More examples from an already well-covered family may add little. Comparing candidate peers under a fixed budget could test this proposition without treating training volume as a proxy for complementary coverage.

**Updated Phrasly version:**

> It would seem useful to know which families each peer provides support for, how distinctive the supporting features are, and for how long they would continue to be useful. Additional examples of other members of a sufficiently well-supported family would be unlikely to be very beneficial. Hence, with a fixed amount of data to be transferred, peers could be compared directly.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For partner selection it would seem useful to know which families each peer provides support for, how distinctive the supporting features are, and for how long they would continue to be useful. Additional examples of other members of a sufficiently well-supported family would be unlikely to be very beneficial. Hence, with a fixed training budget, peers could be compared directly without treating volume as a proxy for complementary coverage.
~~~

**Corrections and rationale:** Partner selection concerns fixed training budgets, not raw data transfer.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 121 — Threats to Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 4–4)

**Location:** Threats to Validity, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> The estimates are conditional on the intervention, evaluable families and operating points in one reconstructed corpus.

**Updated Phrasly version:**

> All results will of course be specific to the intervention, the set of eligible families and the desired operating point or points.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All results will of course be specific to the intervention, the set of eligible families and the desired operating point or points in one reconstructed corpus.
~~~

**Corrections and rationale:** Restored single-corpus restriction.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 122 — Threats to Validity › Construct and Internal Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 8–8)

**Location:** Threats to Validity › Construct and Internal Validity, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Replacing rows changes covariates and potentially optimization trajectories. Even matched replacement prioritizes calendar month only where possible. Neither the controls nor the retrospective use of test negatives identifies the contribution of individual features or isolates a pure transfer mechanism. Natural scarcity further permits target-side learning.

**Updated Phrasly version:**

> Any row replacement will alter many covariate values, and so may alter subsequent optimization. As described, only calendar month was guaranteed to be preserved. There is no means to determine the relative importance of different features, or to establish purely positive transfer, using either the controls or the historical test set. There will generally also be insufficient support on the target.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Any row replacement can alter covariate values, and so may alter subsequent optimization. As described, matched replacement prioritized calendar month only where possible. There is no means to determine the relative importance of different features, or to establish a pure transfer mechanism, using either the controls or the retrospective use of test negatives. Natural scarcity further permits target-side learning.
~~~

**Corrections and rationale:** Month is a preference. Restored limited mechanism identification and natural target exposure.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 123 — Threats to Validity › Construct and Internal Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 10–10)

**Location:** Threats to Validity › Construct and Internal Validity, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Antivirus-derived family labels lack independent validation (Sebastián & Caballero, 2020). Exact package and vector grouping can miss repackaged relatives with changed identifiers and features, a potential source of bias (Arp et al., 2022). Support-based partition and target selection favor well-represented families. The first-candidate diagnostic removes the partition search but retains eligibility requirements. Sparse, weakly labeled and temporally unsupported strata remain underrepresented.

**Updated Phrasly version:**

> There is no 'gold standard' against which to compare antivirus families (Sebastián and Caballero, 2020). Grouping by exact package and vectors would fail to detect many variants of the same family, introducing bias (Arp et al., 2022). Dividing by support, and selecting targets accordingly, will tend to over-represent families with much support. Selection of the first suitable candidate obviates the need to search over all partitions, but there are still eligibility criteria. Many families, and time periods, will have little or no support and only unreliable labels.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
The antivirus-derived family labels lack independent validation \parencite{Sebastian2020}. Grouping by exact package and vectors can miss repackaged relatives with changed identifiers and features, potentially introducing bias \parencite{Arp2022}. Selecting partitions by support, and selecting targets accordingly, will tend to over-represent families with much support. Selection of the first candidate obviates the need to search over all partitions, but there are still eligibility criteria. Sparse, weakly labeled and temporally unsupported strata remain underrepresented.
~~~

**Corrections and rationale:** Restored conditional linkage risk, validation scope and underrepresented strata.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 124 — Threats to Validity › Statistical and Temporal Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 14–14)

**Location:** Threats to Validity › Statistical and Temporal Validity, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Ten paired seeds reuse applications and families from a single corpus. BCa intervals describe variation across the implemented draws, with limited information about tails. Identity resampling addresses dependence among related rows conditional on fitted models. Neither procedure supplies independent real-world federations. Some subgroups have fewer seeds, and the many overlapping exploratory comparisons lack a joint multiplicity correction.

**Updated Phrasly version:**

> All 10 pairs of seeds were drawn from the same set of applications and families. The BCa confidence intervals reflect only the variability due to this resampling procedure. Resampling by identity allows for correlation between rows belonging to the same application, given the estimated parameters. None of these would correspond to sets of applications actually deployed by different organizations. The number of seeds is small for some groups, and there has been no attempt to control overall error rate given the large number of exploratory analyses.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All 10 paired seeds reuse applications and families from one corpus. The BCa confidence intervals reflect variability across the implemented draws, with limited information about tails. Resampling by identity allows for correlation between related rows, given the estimated parameters. Neither procedure supplies independent real-world federations. The number of seeds is small for some groups, and there has been no attempt to jointly adjust the many overlapping exploratory comparisons for multiplicity.
~~~

**Corrections and rationale:** Clarified paired draws, tail uncertainty, identity dependence and exploratory multiplicity.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 125 — Threats to Validity › Statistical and Temporal Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 16–16)

**Location:** Threats to Validity › Statistical and Temporal Validity, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Primary grouped splits allow overlapping time periods (Pendlebury et al., 2019). The retrospective study retains two domains and uses submission month as a proxy for first observation. Historical fitting of transformations cannot establish historical availability of the upstream vocabulary or labels. Chronological and randomized protocols differ in membership and support, precluding isolation of drift as the cause of their differences.

**Updated Phrasly version:**

> Groups may span overlapping periods (Pendlebury et al., 2019). This analysis was restricted to 2 domains, and date of submission is only approximate to first sighting. Fitting transformations to historical data gives no indication of the range of values and labels that would have been available earlier. Chronological and random splits will generally differ both in the applications included and in support.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Primary grouped splits may span overlapping periods \parencite{Pendlebury2019}. The retrospective analysis was restricted to 2 domains, and submission month is only a proxy for first observation. Fitting transformations to historical data gives no indication of the upstream vocabulary and labels that would have been available earlier. Chronological and random splits will generally differ both in the applications included and in support, precluding isolation of drift as the cause of their differences.
~~~

**Corrections and rationale:** Separated primary and retrospective splits and restored vocabulary and drift qualifications.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 126 — Threats to Validity › External and Operational Validity

**Source file:** `chapter/latex/sections/threats-to-validity.tex` (lines 20–20)

**Location:** Threats to Validity › External and Operational Validity, paragraph 1 of 1 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Benchmark prevalence and fixed budgets need not match independent organizations. Delayed labels, changing enrollment and shifts in benign scores can alter realized operating points. Analyst workload, communication cost and deployment latency were unmeasured. Model updates and shared preprocessing may disclose training information. The study establishes neither privacy guarantees nor robustness to malicious participants.

**Updated Phrasly version:**

> Prevalence in the benchmark set and the amount of data allowed to be transferred are unlikely to correspond to those of any actual organization. The true operating point will depend on label delay, the rate of new applications added and on the distribution of benign scores. Time for analysts to review alerts, communication overheads and other delays would all be relevant, but were not measured. Periodic re-estimation and common transformations may leak further details of local data. Nothing can be concluded about privacy or resilience to attack.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Prevalence in the benchmark set and the fixed training budgets need not correspond to those of independent organizations. The realized operating point can depend on label delay, changes in client enrollment and on the distribution of benign scores. Time for analysts to review alerts, communication overheads and deployment latency would all be relevant, but were not measured. Model updates and common transformations may leak further details of local data. The study establishes neither privacy guarantees nor robustness to malicious participants.
~~~

**Corrections and rationale:** Restored budget, enrollment, model update and privacy scope.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 127 — Future Research Directions

**Source file:** `chapter/latex/sections/future-research.tex` (lines 4–4)

**Location:** Future Research Directions, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> An external chronological replication should prespecify organizations, family strata and operating objectives, restricting features and labels to those available at each cutoff. Successive windows should track excluded strata, realized false alarms and analyst workload alongside detection, so lack of support remains distinguishable from poor recall.

**Updated Phrasly version:**

> Ideally, an independent set of organizations would be identified, along with target families and desired performance. Features and labels would then be restricted to those known up to the relevant date or dates. In addition to performance, it would be desirable to follow the level of support in the omitted families, the number and rate of false positives, and the burden on analysts.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
For an external chronological replication, an independent set of organizations would be prespecified, along with family strata and operating objectives. Features and labels would then be restricted to those known up to the relevant date or dates. In addition to performance, it would be desirable to follow, over successive windows, the level of support in the omitted families, the number and rate of false positives, and the burden on analysts, distinguishing lack of support from poor recall.
~~~

**Corrections and rationale:** Retained prospective specification and repeated chronological support checks.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 128 — Future Research Directions

**Source file:** `chapter/latex/sections/future-research.tex` (lines 6–6)

**Location:** Future Research Directions, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Compare peers selected for complementary family coverage under matched training and communication budgets. Select blending weights or personalized models on development data subject to nonhidden recall and alert constraints, then evaluate later cohorts. Measure bytes transferred, latency, privacy leakage and adversarial robustness under an explicit threat model, including the cost of privacy protections for rare families.

**Updated Phrasly version:**

> Given fixed budgets for training data and communications, peers providing maximum range of family support should be identified. A weighted average or individual models could then be chosen using appropriate criteria, for example minimum non-hidden recall and maximum allowable false positives, and assessed on subsequent data. Data transferred, delay, degree of privacy and vulnerability to attack should all be quantified, including the impact of any measures taken to ensure privacy, particularly for families with little support.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Given fixed budgets for training data and communications, peers selected for complementary family coverage should be compared. A weighted average or personalized models could then be chosen on development data using appropriate criteria, for example minimum non-hidden recall and maximum allowable false positives, and assessed on subsequent data. Bytes transferred, latency, privacy leakage and vulnerability to attack should all be quantified under an explicit threat model, including the impact of any measures taken to protect privacy, particularly for families with little support.
~~~

**Corrections and rationale:** Restored complementary selection, development data and explicit threat model.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 129 — Conclusion

**Source file:** `chapter/latex/sections/conclusion.tex` (lines 4–4)

**Location:** Conclusion, paragraph 1 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> CTK-Android separates the recall increment associated with relevant peer exposure from the residual change under collaboration without those examples. In four constructed Android domains, the FedAvg exposure contrast accounted for 11.96 pp of the 13.46 pp federation-wide gain. Permutation and wrong-family controls did not reproduce that pattern, and the gain persisted under stricter replacement matching.

**Updated Phrasly version:**

> CTK-Android allows the increase in recall due to peers containing relevant examples to be separated from other effects of federation. For all 4 test domains, the difference with and without exposure to these peers was 11.96 pp out of an overall improvement of 13.46 pp due to federation. None of the controls showed a similar effect, and the difference remained when more stringent criteria were used for row replacement.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
CTK-Android allows the change in recall associated with peer exposure to relevant examples to be separated from the residual change under federation without those examples. Across four constructed Android domains, the FedAvg contrast with and without peer exposure was 11.96 pp out of an federation-wide improvement of 13.46 pp due to federation. Neither permutation nor the wrong-family placebo showed a similar effect, and the difference remained when more stringent criteria were used for row replacement.
~~~

**Corrections and rationale:** Restored incremental contrast, aggregate FedAvg scope and named controls.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 130 — Conclusion

**Source file:** `chapter/latex/sections/conclusion.tex` (lines 6–6)

**Location:** Conclusion, paragraph 2 of 2 flagged body paragraphs in this section

**Original Pangram-flagged text:**

> Some exposure gains repaired deterioration on unseen families. Others extended detection beyond local performance. Neither ensured retention of nonhidden malware detection, which declined under FedAvg but improved with equal-weight score blending. The reversal across feature representations under chronological testing further limits generalization. Evaluating collaboration therefore requires decomposing the gain on targeted threats and checking what remains detectable elsewhere at each client’s realized operating point.

**Updated Phrasly version:**

> Some resulted in recovery of lost recall against other unseen families. Some detected malware beyond that client's local capability. However, none guaranteed continued good performance against all other unseen malware, as measured locally. This was poor overall under FedAvg, although better with averaging scores with equal weight. The fact that results reversed, depending on features used, when testing chronologically is another cause for concern. It is thus necessary to consider both the amount of improvement against targets, and the level of recall against remaining malware, for each client and threshold.

**Status:** Completed

**Integration:** D — Accepted

**Final LaTeX span:**

~~~latex
Some exposure gains repaired lost recall on unseen families. Others extended detection beyond local performance. Neither ensured retention of nonhidden malware detection, which declined under FedAvg but improved with equal-weight score blending. The fact that results reversed, depending on features used, when testing chronologically is another cause for concern. It is thus necessary to decompose the improvement against target families and check the level of recall against remaining malware, at each client's realized operating point.
~~~

**Corrections and rationale:** Restored same-family repair, nonhidden losses and decomposition at realized operating points.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 131 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 3–4)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> The difference in recall achieved by collaborative training allowing selected families at peer clients versus no such families at any client, for a given evaluation and calibration method.

**Updated Phrasly version:**

> Increase in recall against these families as a result of other clients training on them, for fixed test data and method of threshold calibration.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Difference in recall against selected families with other clients allowed to train on them versus no such families at any client, for fixed test data and method of threshold calibration.
~~~

**Corrections and rationale:** CTK is signed and compares peer eligibility with absence everywhere.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 132 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 6–7)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> An intervention to control which clients may train on selected families, holding constant the fit budgets and rows held out for evaluation.

**Updated Phrasly version:**

> Restriction of training with these families to a subset of clients. All clients would have the same number of fits and the same number of rows to test.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Restriction of training on selected families to eligible clients, with the same fit budgets and held-out test rows across arms.
~~~

**Corrections and rationale:** Budgets and test cases are fixed across arms, not equal across clients.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 133 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 9–10)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> The total number of training examples of one assigned family actually selected across all eligible peers. In the exact-dose design, target exposure remains zero.

**Updated Phrasly version:**

> Total rows from the assigned family trained on by all other clients allowed to train with this family. This would of course be 0 for exact-dose.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Total rows from the assigned family trained on by all other clients allowed to train with this family. Target exposure remains zero in the exact-dose design.
~~~

**Corrections and rationale:** Zero exposure applies to the target only.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 134 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 12–13)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> The fraction of benign applications flagged. The nominal rate guides threshold selection. The empirical calibration rate can differ because of ties and discretization. The realized test rate uses held-out benign applications.

**Updated Phrasly version:**

> Proportion of benigns classified positive. This would be set at some desired level, although the actual calibration proportion may be higher due to ties. Test FPR refers to benigns held out from calibration.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Proportion of benigns classified positive. The desired level guides threshold selection, although the actual calibration proportion may differ due to ties and discretization. Test FPR refers to held-out benign test applications.
~~~

**Corrections and rationale:** Distinguished nominal, empirical and held-out rates without assuming the direction of deviation.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 135 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 15–16)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> Clients train on their own local data and a central process aggregates model weights or equivalent quantities.

**Updated Phrasly version:**

> All clients fit models using only local rows, with the parameters (or other sufficient statistics) combined centrally.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
All clients fit models using only local rows, with the parameters (or equivalent quantities) combined centrally.
~~~

**Corrections and rationale:** Sufficiency is not assumed.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 136 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 18–19)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> Federation-wide unseen recall is the recall obtained over test rows from across the federation that belong to the target’s pool of families. In the main analyses, all target clients eligible in a given seed are weighted equally.

**Updated Phrasly version:**

> Recall against all rows to test from all clients, from the target's assigned set of families. Except where stated otherwise, targets were given equal weight, that is, all targets eligible for a particular seed.

**Status:** Completed

**Integration:** A — Accepted

**Final LaTeX span:**

~~~latex
Recall against all rows to test from all clients, from the target's assigned set of families. Except where stated otherwise, targets were given equal weight, that is, all targets eligible for a particular seed.
~~~

**Corrections and rationale:** None.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 137 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 21–22)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> Any one of the labeled families withheld from the set of training data available to a particular target client in the peer-present condition.

**Updated Phrasly version:**

> One of the families represented in the test data but not included in the fit rows for that target.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
One of the labeled families withheld from the target's fit rows in the peer-present condition.
~~~

**Corrections and rationale:** Restored intentional withholding under peer presence.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 138 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 24–25)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> A decline in a specified detection outcome after collaboration or exposure relative to the stated comparator.

**Updated Phrasly version:**

> Loss of sensitivity to some class or classes of malware as a consequence of training with other clients' data, or allowing exposure to these families.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Loss in a specified detection outcome relative to the stated comparator after collaborative training or exposure to selected families.
~~~

**Corrections and rationale:** Restored general detection outcome and explicit comparator.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 139 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 27–28)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> Own-domain test malware not belonging to the set of assigned families, as determined at that client. The population can include some families not represented in the fit data sample.

**Updated Phrasly version:**

> Other malware in the client's own test data (that is, from families other than those assigned to it). There may be other families represented, but not included in the rows selected for fitting.

**Status:** Completed

**Integration:** A — Accepted

**Final LaTeX span:**

~~~latex
Other malware in the client's own test data (that is, from families other than those assigned to it). There may be other families represented, but not included in the rows selected for fitting.
~~~

**Corrections and rationale:** None.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 140 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 30–31)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> The proportion of assigned-family test malware detected within a target’s own domain. The primary own-domain summary weights supported targets equally.

**Updated Phrasly version:**

> Recall against assigned families in the target's own test data. For the principal summaries, all supported targets were given equal weight.

**Status:** Completed

**Integration:** A — Accepted

**Final LaTeX span:**

~~~latex
Recall against assigned families in the target's own test data. For the principal summaries, all supported targets were given equal weight.
~~~

**Corrections and rationale:** None.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.


---

### Passage 141 — Key Terms and Definitions

**Source file:** `chapter/latex/sections/key-terms.tex` (lines 33–34)

**Location:** Key Terms and Definitions, Key Terms entry (term label removed)

**Original Pangram-flagged text:**

> The difference in recall achieved by collaborative training with no selected families at any client compared to the corresponding local-only baseline. It can reflect additional fit data and collaborative fit and calibration.

**Updated Phrasly version:**

> Increase in recall due to collaboration when none of the other clients trained with any of these families, compared with fitting and calibrating locally only. This may be due in part or whole to greater numbers of rows for fitting.

**Status:** Completed

**Integration:** C — Accepted

**Final LaTeX span:**

~~~latex
Change in recall with collaboration when none of the clients trained with any of the selected families, compared with fitting and calibrating locally only. This may be due to greater numbers of rows for fitting, collaborative fitting or calibration.
~~~

**Corrections and rationale:** Restored signed contrast, absence at every client and fitting and calibration effects. Made the definition self-contained.

**LaTeX:** Integrated and compiled. **Word:** Synchronized. **Verification:** Source span, Word equivalence and rendered layout checked.

---
