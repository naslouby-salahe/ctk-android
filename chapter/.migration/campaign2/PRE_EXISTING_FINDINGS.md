# Pre-existing findings (reported, NOT corrected — scientific/bibliographic content is out of scope)
Bibliography (source: independent check, evidence/reference_verification_agent.md; the DOCX faithfully mirrors the finalized latex/main.pdf rendering):
1. Patel2026 (FL-MalDrift): Crossref/nature.com first publication 15 Dec 2025; bib/manuscript say 2026 (volume year).
2. Shao2026: 5th author "Wai Shiang, C." vs Crossref family "Shiang" (given "Cheah Wai").
3. Sebastian2020: title "AVClass2" vs published "AVclass2".
4. Li2020 and McMahan2017 print "(pp. 429–450, Vol. 2)" / "(pp. 1273–1282, Vol. 54)"; APA 7 order is "(Vol. 2, pp. 429–450)" — biblatex-apa output in the finalized PDF.
5. Conference-paper entries (Allix2016, Arp2014, Arp2022, Mariconti2017, Pendlebury2019, Sebastian2020) print journal-style "Booktitle, pages." without "In … (pp. …)" and without publisher — biblatex-apa rendering in the finalized PDF.
6. Hemerik2026 tagged [Lecture notes]; arXiv wording suggests [Preprint]. Haque2026 proceedings page range omitted (optional). Li2021 OpenReview URL not live-checkable (bot challenge).
Arp citation "(Arp et al., 2014, 2022; Mariconti et al., 2017)": verified correct (both shorten to "Arp et al."; different years; alphabetical by first author then year; biblatex-apa + biber reproduces it; APA site itself was not machine-readable → secondary APA evidence). Reference list order Arp 2022 before Arp 2014 is correct (2nd author Quiring < Spreitzenbarth).
Manuscript: Key Terms are not in alphabetical order (source order); "instance x" upright x (source); inline R^g_{a,s} is introduced right after Eq.(1) which defines only r (source wording).
