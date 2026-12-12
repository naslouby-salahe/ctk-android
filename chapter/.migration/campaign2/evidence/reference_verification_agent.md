# Independent reference verification (read-only check; nothing corrected)

Date of check: 2026-12-12. Inputs: `chapter/latex/references.bib` (31 entries), `references_pdf/` + `reference-inventory.csv`, `.migration/staging/cites_rendered.json` (31 rendered refs, 50 cites).
Sources: Crossref REST (generic UA, raw JSON in scratchpad), arXiv API + DataCite/doi.org for arXiv DOIs, publisher pages (USENIX, Nature, PMLR, MLSys, ICLR proceedings, CEUR), local PDFs (pdftotext p.1).
Verdicts: MATCH / MINOR (case, diacritics, formatting) / MISMATCH (substantive) / UNVERIFIABLE.

Summary: 31 entries, all exist and all DOIs resolve (21 Crossref 200, 3 arXiv DOIs resolve via doi.org). 1 MISMATCH (Patel2026 year), 5 MINOR, 25 MATCH. No author-order, volume/issue, page or DOI errors found.

## Per-entry table

| Key | Source used | Verdict | Details |
|---|---|---|---|
| Allix2016 | Crossref | MATCH | Crossref splits title "AndroZoo" + subtitle "collecting millions of Android apps for the research community"; authors, pp. 468-471, ACM, 2016 match. |
| Arp2014 | Crossref | MINOR | Authors/order (5), title, 2014, Internet Society match. Crossref container title is "Proceedings 2014 Network and Distributed System Security Symposium" (bib omits year; no pages in record). |
| Arp2022 | USENIX page (citation_* meta; no DOI exists) | MATCH | 8 authors in same order, title (Dos and Don'ts), 31st USENIX Security Symposium, 2022, pp. 3971-3988, URL live. |
| Augello2025 | Crossref | MATCH | Comput. Secur. 152, art. 104361, May 2025. (Crossref returns "&amp;" in journal name; cosmetic.) |
| Augello2026 | CEUR Vol-4198 TOC + local PDF p.1 | MATCH | paper5, 3 authors, title, ITASEC & SERICS 2026 (Cagliari, 9-13 Feb 2026), CEUR vol 4198, no page numbers, no DOI. |
| Ciaramella2026 | Crossref | MINOR | 5 authors/order, vol 189, art. 107892, issued 2026-01 match. Crossref title capitalizes "Federated Machine Learning"; bib uses sentence case (acceptable). DOI contains 2025 (online ahead of issue). |
| Ciaramella2026b | Crossref + PDF header | MATCH | 4 authors, IJIS 25(3), art. 102, online 28 May 2026. |
| Darwish2025 | arXiv API, doi.org | MATCH | arXiv 2507.07258, 4 authors, title, submitted 2025-07-09. |
| Feng2025 | Crossref + arXiv-version PDF | MINOR | Order, vol 22(4), pp. 4398-4411, issued 2025-07 match. Crossref splits compound surnames differently (family "Celdran", given "Alberto Huertas"; family "Assen"/"Perez"; "Sanchez, Pedro Miguel Sanchez"). Bib/PDF keep "Huertas Celdran", "Martinez Perez", "von der Assen" as units. Name-parsing ambiguity only. |
| Galvez2021 | Crossref | MATCH | PoPETs 2021(4), 96-116 (online 2021-07-23, print 2021-10). |
| Haque2026 | proceedings.iclr.cc meta + PDF header | MATCH | 7 authors/order, ICLR 2026; proceedings gives pp. 139836-139865, date 2026-04-20 (bib has URL only; pages optional). Proceedings meta splits "Mahmuduzzaman Kamol"/"Jahangir Alam" (cosmetic; PDF has "Md ..."). |
| Hemerik2026 | arXiv API, DataCite, PDF | MATCH | arXiv 2606.26781v1, 25 Jun 2026, title "Multiple testing", sole author; abstract says earlier version served as lecture notes. |
| Ishfaq2026 | Crossref | MATCH | PLOS One 21(1), e0339907, 2026-01-07. |
| Jiang2022 | Crossref | MATCH | Entropy 24(7), 919 (article number), 2022. |
| Kamol2026 | arXiv API, doi.org | MATCH | arXiv 2605.06894, 8 authors/order, submitted 2026-05-07. |
| Lee2023 | Crossref | MATCH | Sensors 23(4), 2198, 2023-02-15. |
| Li2020 | MLSys proceedings page + BibTeX | MATCH | 6 authors, vol 2, pp. 429-450, editors Dhillon, Papailiopoulos, Sze, 2020. |
| Li2021 | arXiv API 2102.07623 + local PDF ("Published as a conference paper at ICLR 2021") | MATCH (URL not live-checked) | Title/5 authors/order match. openreview.net returned a bot challenge (403), so the forum URL itself is UNVERIFIABLE by me; ICLR 2021 venue confirmed via PDF/arXiv comment. |
| Liu2026 | Crossref + PDF | MATCH | Cybersecurity 9(1), 197, online 2026-07-29. |
| Mariconti2017 | Crossref | MINOR | 6 authors/order, 2017, Internet Society match; Crossref container "Proceedings 2017 Network and Distributed System Security Symposium" (bib omits year). |
| McMahan2017 | PMLR page + .bib | MATCH | AISTATS (Proc. 20th), PMLR 54, pp. 1273-1282, editors Singh & Zhu, 2017-04-10. PMLR lists "Brendan McMahan"; bib "H. Brendan" matches the paper. |
| Ongun2025 | Crossref | MATCH | TIFS 20, 10434-10448, 2025. |
| Patel2026 (FL-MalDrift) | Crossref + nature.com meta + PDF | MISMATCH | Year. Crossref `issued`, nature.com `dc.date`/`datePublished` and `citation_online_date` all say 2025-12-15 (Published: 15 December 2025). Bib/render say 2026 (volume 16 is the 2026 volume; art. 1821, issue 1 match). Authors, title, DOI match. Decide whether to follow publication date (2025) or volume year (2026). |
| Pendlebury2019 | USENIX page meta | MATCH | 5 authors/order, 28th USENIX Security, pp. 729-746, 2019. An errata slip also exists (inventory). |
| Popoola2022 | Crossref | MATCH | IoT-J 9(5), 3930-3944, 2022-03-01. |
| Sebastian2020 | Crossref | MINOR | Title casing: Crossref/ACM "AV**c**lass2", bib "AV**C**lass2". Rest (pp. 42-53, ACSAC 2020, accent in Sebastian) matches. |
| Shao2026 | Crossref + PDF p.1 (J-STAGE final) | MINOR | Vol E109.A(11), pp. 1811-1820, 2026-11-01 match. 5th author: Crossref given "Cheah Wai", family "SHIANG"; PDF byline "Cheah WAI SHIANG"; bib/render treat "Wai Shiang" as the surname ("Wai Shiang, C."). Surname parsing is not settled by the source; flag for author-preference check. |
| Sabbah2026 | Crossref | MATCH | TDSC 23(4), 8292-8306, 2026-07. (Local PDF is arXiv v1 2507.22231, not the final version.) |
| Khreasat2026 | Crossref + PDF | MATCH | IEEE Access 14, 140130-140145; PDF confirms "Gonzalez" with accent (Crossref drops it); published 8 Sep 2026. |
| Patel2026b | Crossref + PDF | MATCH | Discover Computing 29(1), 895, 2026-11-17. Crossref/PDF title uses lowercase "android"; bib capitalizes (correct). |
| Zhang2026 | Crossref + PDF | MATCH | MMAA 9(2), 16-22, 2026-07-20. |

## Arp grouped citation: "(Arp et al., 2014, 2022; Mariconti et al., 2017)"

Access note: apastyle.apa.org returns an Incapsula bot-challenge page (about 1 KB) to curl and to the fetch tool. I did not circumvent it, so the APA pages and manual were not read directly. The APA evidence below is secondary or indirect, and manual section numbers could not be verified.

Evidence:
1. APA Style page "Citing multiple works" (https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/multiple-works). Only a search-result excerpt was available. It says works in one parenthesis go in alphabetical order separated by semicolons, and works by the same author list the name once with years in chronological order. Section numbers seen only second-hand: Publication Manual 7th ed. 8.12 (multiple works), 8.17/8.18 (number of authors, et al.). These are not verified.
2. University guides that quote the manual: Swansea (https://libguides.swansea.ac.uk/APA7Referencing/MoreThanOneWorkCited) says to alphabetize works in the same parentheses by author, and to order works by the same authors by year, e.g. (Davies, 2018, 2020, 2022). Auckland (https://auckland.libguides.com/apa7th/author-variations) says to use first author + et al. for 3+ authors and to add names only when shortened forms are otherwise identical (the guide says "different works shorten to the same in-text form").
3. biblatex-apa v9.17 (installed texlive copy, `apa.bbx`): `mincitenames=1, maxcitenames=2` (3+ authors become "First et al."), `uniquelist=minyear` (names are added only to separate otherwise-identical same-year cites), `sortcites=true` with a sort key built from the APA 8.17/8.18 visible names. The documentation (section 4.1) cites APA 8.11 for the year-parenthesis rule but has no statement specific to this case.
4. Empirical test: I compiled the project's `references.bib` with biblatex `style=apa` + biber in scratch. `\parencite{Arp2014,Arp2022,Mariconti2017}` and the reversed key order both gave "(Arp et al., 2014, 2022; Mariconti et al., 2017)". Single cites gave "(Arp et al., 2022)" and "(Arp et al., 2014)".

Conclusion: correct under the general APA 7 rules (cited as secondary evidence above). Both works shorten to the identical first-author form "Arp et al." and differ in year, so no extra names are needed to disambiguate. The same first-author surname is then written once with years in chronological order. The literal APA wording about "the same authors" is not violated, because no source I could read forbids merging works whose shortened form is identical. Strict readers could note that the two author groups differ, but APA's disambiguation rule only requires expanding names when the shortened citations (including year) would be identical.

Ordering rule: parenthetical works are alphabetized by first-author surname, then by year for the same author (Arp before Mariconti, 2014 before 2022). I checked all 6 semicolon-grouped cites in `cites_rendered.json`; all are in alphabetical order. The reference list puts Arp 2022 before Arp 2014, which is correct under APA's rule for the same first author with different coauthors (alphabetical by the second author: Quiring before Spreitzenbarth). Reference-list order and in-text year order therefore intentionally differ.

## Pre-existing inaccuracies (report only, no fix applied)

1. Patel2026 (FL-MalDrift): authoritative first-publication date is 15 Dec 2025, bib/render say 2026.
2. Shao2026: fifth author's surname split ("Wai Shiang, C.") disagrees with Crossref (family "Shiang", given "Cheah Wai").
3. Sebastian2020: title casing "AVClass2" vs published "AVclass2".
4. Rendered APA entries Li2020 and McMahan2017 print "(pp. 429-450, Vol. 2)" and "(pp. 1273-1282, Vol. 54)"; APA 7 order is "(Vol. 2, pp. 429-450)".
5. Rendered conference papers (Allix2016, Arp2014, Arp2022, Mariconti2017, Pendlebury2019, Sebastian2020) use journal-style "Booktitle, pages." and drop the bib `publisher`, while McMahan/Li2020 use "In ... (pp.)" style and the LaTeX chapter's own list (`CTK-Android_Chapter.tex` ~line 460) uses "In *Booktitle* (pp. ...). Publisher." Inconsistent between the DOCX render and the LaTeX list.
6. Arp2014 and Mariconti2017: Crossref container title includes the year ("Proceedings 2014/2017 ..."); bib omits it (minor, not necessarily wrong).
7. Haque2026: ICLR proceedings give page range 139836-139865, absent from the bib/render (optional).
8. Hemerik2026: tagged "[Lecture notes]"; arXiv's own wording is that an earlier version served as lecture notes, so "[Preprint]" may be more accurate for consistency with the other arXiv items.
9. Li2021: OpenReview URL could not be live-checked (bot challenge). Local PDFs for Sabbah2026 and Feng2025 are arXiv versions, not the published versions.
10. biblatex-built bibliography (scratch test) shows Arp2022 booktitle printed as "31st USENIX Security Symposium, 3971-3988" without "In ... (pp.)", matching item 5's journal-style rendering.
