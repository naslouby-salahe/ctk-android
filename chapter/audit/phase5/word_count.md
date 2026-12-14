# Native Microsoft Word counts

Word 16.0 build 16.0.20625 opened both documents read-only and repaginated them. ComputeStatistics(wdStatisticWords, true) gave the inclusive totals, identical with notes disabled. Counts sum the non-table paragraph ranges and whole table ranges separately to avoid Word end-of-cell artifacts. Images contribute no embedded text. No footnotes, hidden text or count adjustments. Section rows include subheadings, numbered lists and Word's equation treatment. Abstract text excludes its heading and keywords. Main scientific body means Introduction through Conclusion including headings but excluding displays in the exhibit and table rows. This definition excludes the abstract, front and back matter. It differs from the preliminary estimate in the brief.

| Component | Before | Final | Removed |
|---|---:|---:|---:|
| Front matter, Abstract heading and keywords | 42 | 60 | -18 |
| Abstract text | 125 | 126 | -1 |
| Introduction, questions and contributions | 1115 | 704 | 411 |
| Background and related work | 2008 | 1005 | 1003 |
| CTK framework | 747 | 482 | 265 |
| Dataset and design | 1610 | 1041 | 569 |
| Learning and evaluation | 1522 | 1041 | 481 |
| Results | 3680 | 2447 | 1233 |
| Discussion | 1034 | 698 | 336 |
| Threats | 698 | 307 | 391 |
| Future research | 229 | 104 | 125 |
| Conclusion | 300 | 120 | 180 |
| Captions, notes and figure paragraphs | 734 | 699 | 35 |
| Table cells | 653 | 653 | 0 |
| AI assistance disclosure | 0 | 27 | -27 |
| References including heading | 951 | 951 | 0 |
| Key terms including heading | 326 | 314 | 12 |
| **Inclusive** | **15,774** | **10,779** | **4,995** |
| Scientific body subtotal | 12943 | 7949 | 4994 |
| Scientific body including exhibits | 14330 | 9301 | 5029 |

The inclusive reduction is 31.67%. The 10,500–11,000 target and the call's inclusive 10,000 minimum are met. No additional readings. The first cut yielded 9,888 words. Restoring endpoint interpretation, sampling details, exact replication steps and the archived repair example brought the count to 10,779. Subsequent layout passes measured 10,779 each. The double-anonymized copy has 10,760 words. Both final Word layouts have 48 pages, down from 60. LaTeX went from 33 to 26 pages.
