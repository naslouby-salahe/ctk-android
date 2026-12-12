# Reference comparison report (campaign 2)

candidate: campaign2/staging/c2h.docx

- bib entries: 31; baseline DOCX reference paragraphs: 31; candidate: 31; biblatex-apa rendered: 31
- baseline runs == candidate runs (text+italic), all entries: True
- candidate runs == biblatex-apa rendering (text+italic): True
- Reference style indent baseline {'{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hanging': '720', '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}left': '720'} candidate {'{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hanging': '720', '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}left': '720'} (left 720 twips + hanging 720 = 0.5 in)

| key | authors in order | year | title | venue/publisher | pages | DOI/URL | status |
|---|---|---|---|---|---|---|---|
| Allix2016 | ok | ok | ok | ok | ok | ok | PASS |
| Arp2022 | ok | ok | ok | ok | ok | ok | PASS |
| Arp2014 | ok | ok | ok | ok | ok | ok | PASS |
| Augello2025 | ok | ok | ok | ok | ok | ok | PASS |
| Augello2026 | ok | ok | ok | ok | ok | ok | PASS |
| Ciaramella2026 | ok | ok | ok | ok | ok | ok | PASS |
| Ciaramella2026b | ok | ok | ok | ok | ok | ok | PASS |
| Darwish2025 | ok | ok | ok | ok | ok | ok | PASS |
| Feng2025 | ok | ok | ok | ok | ok | ok | PASS |
| Galvez2021 | ok | ok | ok | ok | ok | ok | PASS |
| Haque2026 | ok | ok | ok | ok | ok | ok | PASS |
| Hemerik2026 | ok | ok | ok | ok | ok | ok | PASS |
| Ishfaq2026 | ok | ok | ok | ok | ok | ok | PASS |
| Jiang2022 | ok | ok | ok | ok | ok | ok | PASS |
| Kamol2026 | ok | ok | ok | ok | ok | ok | PASS |
| Khreasat2026 | ok | ok | ok | ok | ok | ok | PASS |
| Lee2023 | ok | ok | ok | ok | ok | ok | PASS |
| Li2020 | ok | ok | ok | ok | ok | ok | PASS |
| Li2021 | ok | ok | ok | ok | ok | ok | PASS |
| Liu2026 | ok | ok | ok | ok | ok | ok | PASS |
| Mariconti2017 | ok | ok | ok | ok | ok | ok | PASS |
| McMahan2017 | ok | ok | ok | ok | ok | ok | PASS |
| Ongun2025 | ok | ok | ok | ok | ok | ok | PASS |
| Patel2026b | ok | ok | ok | ok | ok | ok | PASS |
| Patel2026 | ok | ok | ok | ok | ok | ok | PASS |
| Pendlebury2019 | ok | ok | ok | ok | ok | ok | PASS |
| Popoola2022 | ok | ok | ok | ok | ok | ok | PASS |
| Sabbah2026 | ok | ok | ok | ok | ok | ok | PASS |
| Sebastian2020 | ok | ok | ok | ok | ok | ok | PASS |
| Shao2026 | ok | ok | ok | ok | ok | ok | PASS |
| Zhang2026 | ok | ok | ok | ok | ok | ok | PASS |
- bib entries each matched exactly once to a rendered/DOCX entry: True (assert above)

- alphabetical order of candidate list (by author string up to year): True  (strict string sort; APA letter-by-letter nuance reviewed by eye)
- in-text citations expected 50; found in document order in candidate body: 50; missing []; present but not re-found by greedy sequential scan: ['Ishfaq et al. (2026)', 'Popoola et al. (2022)'] (strict order check is done by audit_g3g4_refs.py: 50/50)
- body text identical baseline vs candidate except authorized edits: see diff_*.md
- entries failing field checks: 0
- distinct citation strings: 38; unique cited groups example: ['(Allix et al., 2016)', '(Allix et al., 2016; Haque et al., 2026)', '(Arp et al., 2014)', '(Arp et al., 2014, 2022; Mariconti et al., 2017)', '(Arp et al., 2022)']
