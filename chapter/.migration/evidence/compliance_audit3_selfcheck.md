# Compliance audit 3

Candidate: `FINAL_CANDIDATE.docx` sha256 `6fcaeaf3f78f7b0a4b074f957369f56480cd318f743eae21b1a1e5c167d712a8`  
Requirement register: PUBLISHER_REQUIREMENTS.md (verified 2026-12-12). Package problems: none; hidden artifacts: {'<w:ins ': 0, '<w:del ': 0, '<w:commentRangeStart': 0, '<w:vanish': 0, '<w:fldSimple': 0, '<w:footnoteReference': 0, '<w:bookmarkStart': 0}.

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R01 | ≥10,000 words incl. references/related readings | **PASS** | python count 15769; Word count in render stats (≈15.8k); references 937 words included |
| R02 | Microsoft Word .docx | **PASS** | Opens in Word 16.0 (compat mode 15), zero revisions/comments; no LaTeX file delivered |
| R03 | Original, English, in scope | **AUTHOR ACTION REQUIRED** | English text verified; originality / scope / 80%-new-material cannot be attested by migration |
| R04 | APA 7 formatting | **PASS** | styles measured: Normal Times New Roman 12.0 pt, line 2.0, indent 0.5 in; author–date citations; hanging-indent references |
| R05 | Title ≤100 chars | **PASS** | 69 chars |
| R06 | Subtitle ≤50 chars | **PASS** | 27 chars |
| R07 | Title/subtitle title case, not all caps | **PASS** | issues: [] [] |
| R08 | Abstract 100–150 words, third person | **PASS** | 125 words; first-person tokens: [] |
| R09 | APA 7 heading levels | **UNVERIFIED** | L1 centred bold (14), L2 left bold (29); APA/OWL pages refused automated fetch so rules rest on the Publication Manual, not on a fetched official page; heading title-case issues: none |
| R10 | Separate .tif figure files | **PASS** | 9 TIFFs in figures_submission/, max 746 KB (limit 100 MB) |
| R11 | Width 6.25–8.5 in at ≥300 dpi | **PASS** | all 6.6 in wide at 600 dpi (3960 px); DOCX placement 6.5 in wide |
| R12 | Figure text ≥6 pt | **PASS** | measured from vector sources: smallest text 8.0 pt (Figure 3) when scaled to 6.5 in |
| R13 | Readable in grayscale; no colour references in captions | **PASS** | grayscale conversions inspected for all 9 figures (information carried by shape/fill/text); caption/note colour-word scan: ['shaded'] ('shaded' describes a grey band, not a colour) |
| R14 | Caption format “Figure 1. …”, above object, not inside image | **PASS** | captions are typed paragraphs above each object; images contain only in-figure panel headings (e.g. Figure 1 “Assign one malware family to a target”), no figure number/caption — author may wish to confirm panel headings are acceptable |
| R15 | Sequential numbering; number in TIFF names | **PASS** | tables [1, 2, 3, 4, 5, 6, 7, 8], figures [1, 2, 3, 4, 5, 6, 7, 8, 9]; files Figure_1.tif … Figure_9.tif |
| R16 | Every figure/table called out; no “below/following” references | **PASS** | callouts per object {'Table 1': 1, 'Table 2': 1, 'Table 3': 1, 'Table 4': 1, 'Table 5': 1, 'Table 6': 2, 'Table 7': 1, 'Table 8': 1, 'Figure 1': 1, 'Figure 2': 1, 'Figure 3': 1, 'Figure 4': 1, 'Figure 5': 1, 'Figure 6': 1, 'Figure 7': 1, 'Figure 8': 1, 'Figure 9': 1}; directional phrases: [] |
| R17 | Tables editable (Word tables) | **PASS** | 8 native w:tbl tables, no table images |
| R18 | ≤15 images (tables count) | **AUTHOR ACTION REQUIRED** | 9 figures + 8 tables = 17 > 15 (recommendation, not a hard rule); IGI asks to contact the editor when exceeding it |
| R19 | Equations in Word Equation Tools/MathType | **PASS** | 13 native OMML objects, none are images; note: author checklist says “must use MathType” while the 2025 math guide accepts Word Equation Tools — MathType objects cannot be produced here, confirm with editor |
| R20 | Display equations numbered (n) via right tab, sequential | **PASS** | 4 display paragraphs numbered (1)–(4) |
| R21 | Inline equation conventions | **PASS** | Latin variables italic; trailing punctuation of display equations kept inside the equation object; simple inline statistics typed as italic text as the guide permits |
| R22 | Pseudocode in Courier New | **NOT APPLICABLE** | no pseudocode/algorithms in manuscript |
| R23 | Author–date citations, no bracketed numbers | **PASS** | 50 in-text citations, all author–date; 50/50 located; no [n] markers |
| R24 | APA reference list; no “et al.” in entries | **PASS** | 31 entries rendered by biblatex-apa from references.bib; metadata audit 0 failed checks; no “et al.” in reference entries |
| R25 | Self-citation balanced | **NOT APPLICABLE** | no listed author appears in references.bib (0 self-citations) |
| R26 | Additional Reading (optional, ≤10) | **NOT APPLICABLE** | none present in source; none added |
| R27 | Key Terms ≥7, at end, own words | **PASS** | 11 terms after references; own-words authorship is an author attestation |
| R28 | Double-anonymised review | **AUTHOR ACTION REQUIRED** | core properties blank (creator/lastModifiedBy empty), but manuscript text identifies authors: title block (names, affiliations) and GitHub URL in Reproducibility section; IGI pages do not specify file-level anonymisation → UNVERIFIED how the editor wants the file; 4 identifying paragraphs: author block kept in its own style so it is one deletion |
| R29 | Professional copy-editing before final submission | **AUTHOR ACTION REQUIRED** | cannot be performed or attested by migration |
| R30 | AI-tool disclosure statement in manuscript | **PASS** | “AI Assistance Disclosure” section preserved verbatim before References |
| R31 | No AI-generated/AI-manipulated images | **AUTHOR ACTION REQUIRED** | figures are script-generated plots/diagrams (latex/figures/rebuild_figures.py) but the disclosure says AI assisted in “revising manuscript graphics”; IGI exempts text-based graphs/tables — author to confirm compliance |
| R32 | Competing-interest statement (after acknowledgement, before funding) | **AUTHOR ACTION REQUIRED** | absent from manuscript; not inserted (would be new content). Suggested IGI wording: “The authors of this publication declare there are no competing interests.” if true |
| R33 | Permissions for third-party images | **AUTHOR ACTION REQUIRED** | figures appear to be original; author to confirm no third-party material |
| R34 | Author items (bio, copyright, affiliation) via eEditorial Discovery | **AUTHOR ACTION REQUIRED** | not part of manuscript file |
| R35 | Submission only via eEditorial Discovery | **AUTHOR ACTION REQUIRED** | not performed (out of scope by instruction) |
| R36 | Explain purpose of equations/figures in text | **PASS** | each figure/table has callout + caption/note; equations introduced and followed by explanatory text (read in source) |
| R37 | Layout defaults (IGI silent → APA 7) | **PASS** | page [8.5, 11.0] in, margins [1.0, 1.0, 1.0, 1.0], TNR 12, double-spaced, 0.5 in indent, page number top right |
| R38 | Publisher house style differs from APA | **NOT APPLICABLE** | informational |

Totals: AUTHOR ACTION REQUIRED 9, NOT APPLICABLE 4, PASS 24, UNVERIFIED 1
