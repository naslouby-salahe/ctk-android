# Independent IGI Global compliance audit 3 (campaign 2, candidate c2e)

Audit date: 2026-12-12. Auditor: independent, read-only apart from this file.

Artifact under audit:
- DOCX `chapter/.migration/campaign2/staging/c2e.docx`, sha256 `f0f3e254dd8441f95ce8feb28cfc1c43a44d6e05d40022149af469a86a37cfb1`. I re-computed this hash and it matches. `render/c2e/docx.sha256` records the same hash.
- Word-rendered PDF `render/c2e/c2e_word.pdf`: 60 pages, Producer "Microsoft Word for Microsoft 365".
- TIFFs `chapter/figures_submission/Figure_1..9.tif`.

Method: I built the requirement list from the live official IGI pages first, then tested the DOCX with `unzip` plus python lxml/python-docx, `pdftotext`, PIL, tesseract and Crossref/DataCite/HTTP lookups. I did not read prior reports in `.migration/` until after my own findings were fixed (see the comparison note at the end).

## Sources (fetched live 2026-12-12)

| Tag | URL |
|---|---|
| S1 | https://www.igi-global.com/publish/call-for-papers/call-details/10325 (call for chapters: *Advances in Mobile Application Privacy and Security*, eds. Lachgar and Achbarou) |
| S2 | https://www.igi-global.com/publish/contributor-resources/before-you-write/ (Books section, Manuscript Checklist, Ensuring Research Integrity) |
| S3 | https://www.igi-global.com/publish/contributor-resources/edited-book-author-checklist/ |
| S4 | https://www.igi-global.com/publish/contributor-resources/image-guide/ (HTML) |
| S5 | https://igiprodst.blob.core.windows.net/public-publish/image-guide.pdf (15 pp; this is the PDF image guide; it holds the size, number-of-figures, caption and call-out rules) |
| S6 | https://www.igi-global.com/publish/contributor-resources/book-editorial-policy/ |
| S7 | https://www.igi-global.com/publish/contributor-resources/apa-citation-guidelines |
| S8 | https://igiprodst.blob.core.windows.net/public-publish/math-guide-2025.docx (Mathematical Equation and Pseudocode Guide, May 2025) |
| S9 | https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/apa_headings_and_seriation.html |
| S10 | https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html |
| S11 | https://www.igi-global.com/publish/contributor-resources/ (index of the above) |

Source conflicts noted:
- S2 states a book-chapter minimum of 8,000 words. S1 and S3 state 10,000 words including references and related readings. I applied the stricter 10,000.
- S3 says "all equations must be formatted using MathType". S2 says to type in Word where possible, otherwise MathType. S8, the most specific and most recent (2025), accepts MathType or Microsoft Word Equation Tools. I applied S8. Word equations are therefore compliant.
- S2 and S6 give different copy-editing discounts (15% and 25%). This is irrelevant to compliance.
- The task brief mentions an image width of "6.25–8.5 in" and the caption form "Figure 1. Caption here." Both are confirmed in S5. The HTML image guide S4 holds the size chart only as an image with an empty `src`, so S5 is the authoritative size source.

Status key: PASS, FAIL, NOT APPLICABLE, AUTHOR ACTION REQUIRED, UNVERIFIED. All rows are applicable to a book chapter unless the status is NOT APPLICABLE.

## A. Length, title, abstract, key terms

| ID | Requirement | Source | Verification method | Evidence | Status |
|---|---|---|---|---|---|
| A01 | Full chapter of at least 10,000 words, references and related readings included | S1, S3 (S2 says 8,000; stricter applied) | Count all `w:t` and `m:t` text in `word/document.xml` including tables, captions, references and key terms. Cross-check with `pdftotext` on the Word PDF. | My count is 15,736 words (python-docx, by style) or 15,894 whitespace tokens including math and tables. The PDF text has 15,856 tokens (includes 60 page numbers). Without references (936), tables (653), captions, notes, abstract and front matter, running text plus headings and key terms is 13,253. Every method exceeds 10,000. | PASS |
| A02 | Word-reported count (the "Word count" cross-check) | S1, S3 | Look for a Word-computed statistic in `docProps/app.xml` | `app.xml` has no `<Words>` element and no Word instance is available to me. The only Word artifact is the PDF, whose text count is above. A Word-native figure cannot be obtained independently. | UNVERIFIED |
| A03 | Title at most 100 characters | S2 | `len()` of Title paragraph | "Complementary Threat Knowledge in Federated Android Malware Detection" = 69 characters | PASS |
| A04 | Subtitle at most 50 characters | S2 | `len()` | "A Controlled-Exposure Study" = 27 characters | PASS |
| A05 | Title and subtitle in title case, not all caps; first and last words capitalised; prepositions, conjunctions and articles under 4 letters lowercase | S2 | Script over the Title, Subtitle and all 42 headings | Zero violations in the title, subtitle, all Heading 1 and Heading 2 text, and all 17 caption titles. "in" is lowercase mid-title. None is all caps. | PASS |
| A06 | Abstract of 100–150 words | S2 | Word count of the Abstract Text paragraph | 125 words | PASS |
| A07 | Abstract in the third person | S2 | Read the text and search for I/we/our/us/my | No first-person tokens. The subject is "CTK-Android compared…". | PASS |
| A08 | At least 7 key terms with definitions, placed after the references (and after additional reading, if any), at the end of the paper | S2, S3 | Heading order and count | "Key Terms and Definitions" is Heading 1 at body index 247, after "References" (index 215) and at the end of the document. It holds 11 terms, each a bold term followed by a definition. In the Word PDF it starts on p.59 after References (p.54). | PASS |
| A09 | Key-term definitions in the chapter authors' own words | S2 | Cannot be tested objectively (no similarity tool; the definitions mirror the chapter's own constructs) | Definitions restate chapter-defined constructs (CTK, pooling, dose, and so on). Absence of copying from external sources is an author attestation. | UNVERIFIED |
| A10 | Additional Reading (optional, at most 10 APA references) | S2 | Heading search | No "Additional Reading" section. The item is optional ("if relevant"). | NOT APPLICABLE |

## B. Headings, APA formatting, citations, references

| ID | Requirement | Source | Verification method | Evidence | Status |
|---|---|---|---|---|---|
| B01 | Headings follow APA 7 (L1 centred bold title case; L2 flush-left bold title case; L3 flush-left bold italic) | S2, S9 | Read `styles.xml` for Heading1/2/3 and the heading sequence | Heading1: `jc=center`, bold. Heading2: `jc=left`, bold. Heading3: bold and italic (unused). No skipped levels and no lone sub-heading. Case checked in A05. | PASS |
| B02 | General APA 7 format: 1 in margins, 12 pt Times New Roman, double spacing, 0.5 in first-line indent | S2, S10 | `sectPr`, `Normal` style | `pgMar` 1440 twips on all sides; Letter page; Normal = TNR 12 pt, `line=480` (double), `firstLine=720`. The PDF fonts are TimesNewRomanPSMT, so it renders as intended. | PASS |
| B03 | Every borrowed claim has an APA author-date in-text citation; numeric brackets not allowed; "et al." and "&" rules | S2, S7 | Regex extraction of citations and cross-match against the 31 references | Author-date throughout. All 31 reference entries are cited in the text (cross-match found none uncited and none unmatched). Same-author-year pairs are disambiguated (Ciaramella and Patel 2026 use extended author lists; T. Li and X. Li carry initials). Observation, not a failure: the dataset "Microsoft BIG 2015" is named without a reference entry. | PASS |
| B04 | Reference-list entries correctly formatted per APA 7 (IGI returns incorrectly formatted references) | S2, S7 | Read all 31 entries | Elements are correct: DOIs as https://doi.org URLs, article titles in sentence case, journal titles and volumes in italics, article numbers, "&" before the last author. Deviations: (1) the Li et al. 2020 entry has "(pp. 429–450, Vol. 2)" and the McMahan et al. 2017 entry has "(pp. 1273–1282, Vol. 54)". APA 7 order is "(Vol. 2, pp. 429–450)". (2) Several conference-paper entries (Allix, Arp 2014/2022, Mariconti, Pendlebury, Sebastián) are written in the journal-like form "Proceedings…, pages", which is tolerated. | FAIL (minor: 2 entries) |
| B05 | References in a 0.5 in hanging indent | S2 (APA 7) | `Reference` style and direct overrides | `Reference` style `ind left=720 hanging=720`. 31 of 31 paragraphs use the style, with no direct indent overrides. The PDF shows the hanging layout. | PASS |
| B06 | References begin on a new page (APA 7) | S10 / APA 7 | `pageBreakBefore` and PDF page | The "References" heading carries `pageBreakBefore`. It renders at the top of p.54 in the Word PDF. | PASS |
| B07 | References are real and verifiable (unverifiable references lead to rejection) | S2 | Crossref (22 DOIs) and DataCite (arXiv: Darwish, Hemerik, Kamol); HTTP GET of the 7 URL-only entries | All 24 DOI entries resolved. Title, first author and year match the cited entry, with one explained exception: the FL-MalDrift Crossref issue year is 2025 against the cited 2026 (volume 16). Author counts agree where listed. URL entries resolved with matching titles: USENIX Arp 2022, USENIX Pendlebury 2019, ICLR LAMDA, MLSys Li 2020, PMLR McMahan 2017. The CEUR Augello 2026 PDF title page matches. | PASS (30 of 31) |
| B08 | Same, for the one entry I could not confirm live: Li et al. 2021 (FedBN), https://openreview.net/forum?id=6YEQUn0QICG | S2 | HTTP GET | HTTP 200, but OpenReview returned a Cloudflare challenge ("Verifying your browser"), and the API returned `ChallengeRequiredError`. The content could not be read. | UNVERIFIED |
| B09 | No AI used to generate, format, add or replace references; the author verified each against its source | S2 | Process attestation, not testable from the file | I verified existence (B07) but cannot establish how the list was produced. Repository records show AI tooling in the project (see E01). | AUTHOR ACTION REQUIRED |
| B10 | Self-citation limited and accompanied by diverse citations | S2 | Compare author-block surnames with reference authors | 0 of 31 references are by Naslouby, Lachgar or Hrimech. | PASS |

## C. Figures, tables, equations in the DOCX

| ID | Requirement | Source | Verification method | Evidence | Status |
|---|---|---|---|---|---|
| C01 | Figure caption format "Figure 1. Caption here." | S5 | Regex `^Figure \d+\. \S` on all `Figure Caption` paragraphs | 9 of 9 match, e.g. "Figure 1. Controlled Exposure and Paired Evaluation". | PASS |
| C02 | Table caption format "Table 1. …" and a brief caption | S2, S5 | Same regex on `Table Caption` paragraphs | 8 of 8 match. | PASS |
| C03 | Caption typed in the body text directly above the object, outside the image and canvas | S4, S5 | Body-order check: element after each caption | Each of the 9 Figure Caption paragraphs is immediately followed by a drawing paragraph. Each of the 8 Table Caption paragraphs is followed by a `w:tbl`. | PASS |
| C04 | Sequential numbering throughout; the first figure is Figure 1 and the first table is Table 1 | S2, S5 | Order of captions in body | Document order: Table 1, Table 2, Figure 1, Table 3, Figure 2, Table 4, Figure 3, Table 5, Figure 4, Figure 5, Table 6, Figure 6, Figure 7, Figure 8, Table 7, Table 8, Figure 9. Tables 1–8 and Figures 1–9 are each in order with no gaps. | PASS |
| C05 | Every figure and table called out by number in the body text | S2, S5 | Regex search of non-caption, non-note paragraphs (the callouts use non-breaking spaces) | All 17 have a callout. Each first callout precedes its caption. Callout locations (body index): F1 53, F2 68, F3 96, F4 119, F5 130, F6 144, F7 150, F8 158, F9 172; T1 40, T2 50, T3 71, T4 93, T5 119, T6 139 and 152, T7 165, T8 172. | PASS |
| C06 | No directional references ("below", "following", "above") in place of a number | S5 | Regex over the full text | Hits are "following any exclusions" (temporal), "Anzhi above 13%" (numeric) and "following the initially weakest client" (verb). No hit points at a figure or table. | PASS |
| C07 | Tables created natively in Word (or Excel), not images | S2, S5 | `w:tbl` count and `w:drawing` inside tables | 8 native `w:tbl`. Sizes: 7x4, 5x3, 6x5, 7x3, 7x4, 8x7, 8x5, 12x4. None is nested and none contains an image. | PASS |
| C08 | Equations are native Word (OMML) or MathType; not images, drawing tools or LaTeX | S8, S2, S3 | Search `document.xml` for `m:oMath`, `w:pict`, `w:object`, OLE parts, `$` and LaTeX control words | 13 `m:oMath` objects (4 display, 9 inline). 0 `w:pict`, 0 `w:object` and 0 OLE parts. All 9 `w:drawing` elements are the 9 figures. No LaTeX markup. The PDF embeds Cambria Math (TrueType) and renders the equations correctly (page 15 inspected). | PASS |
| C09 | LaTeX files not accepted | S2, S8 | Package listing | The package is a `.docx` with no `.tex`. | PASS |
| C10 | Display equations on their own line, labelled (n) after a right-positioned tab, label outside the equation object, numbered sequentially | S8 | Inspect the XML of the 4 `Equation`-style paragraphs and the style's tab stops | Structure of each: tab, one `m:oMath`, tab, "(n)" as plain text outside the equation. The style has a center tab at 4680 and a right tab at 9360 (the right text margin). Labels (1)–(4) are in order. In the PDF the labels sit flush right. Each display equation is a single `m:oMath`, so it will not break into pieces. | PASS |
| C11 | Punctuation after an equation placed inside the equation object; TrueType math fonts | S8 | Last `m:t` of each display equation; PDF fonts | Terminal "." or "," is inside `m:oMath` in all 4. Font is Cambria Math (TrueType). | PASS |
| C12 | Purpose and use of every figure, table and equation explained in the text | S3 | Read the callout paragraphs | Each figure and table has a callout sentence, and each figure has a "Note." line. The equations are introduced and defined in the text ("recall achieved at target c is", "Then:", and "Equation 2 therefore represents…"). Only Equation 2 is cited by number; this is not an IGI requirement. | PASS |

## D. TIFF submission files and figure content

| ID | Requirement | Source | Verification method | Evidence | Status |
|---|---|---|---|---|---|
| D01 | Each figure submitted as a TIFF | S2, S4, S5 | PIL and `file` | 9 files, all `TIFF` (LZW, single frame, RGB, no alpha). | PASS |
| D02 | Resolution at least 300 dpi | S4, S5 | `dpi` metadata and pixel size | 600 x 600 dpi in all 9. Pixel widths are 3960. | PASS |
| D03 | Width 6.25–8.5 in at 300 dpi (minimum 6.25 in) | S5 | Pixels divided by dpi | 3960 px / 600 dpi = 6.60 in wide for all 9 (heights 2.4–4.0 in). That is 13.2 in at 300 dpi, well above the 6.25 in minimum. The figures sit at 6.5 in wide in the DOCX. | PASS |
| D04 | Figure numbers in the .tif filenames | S5 | `ls` | Figure_1.tif … Figure_9.tif | PASS |
| D05 | Each figure at most 100 MB | S3 | File sizes | Largest is 0.76 MB (total about 4.5 MB). | PASS |
| D06 | Figures as separate files, multi-part figures merged into one TIFF | S2, S5 | File count and content | 9 separate files. Multi-panel Figures 4, 6, 7, 8 and 9 are each a single file. | PASS |
| D07 | Text inside figures at least 6 pt (ideal 8–11 pt) | S4, S5 | tesseract word boxes (600 dpi, scaled by 6.5/6.6 for placement) | Estimated smallest text is about 8.2–9 pt (x-height-based) across Figures 1–9. Typical text is 9–18 pt. All are above 6 pt. This is an OCR-based estimate, not a font-metadata reading. | PASS |
| D08 | Legible in grayscale (print is black and white) | S4, S5 | Converted all 9 TIFFs to grayscale and viewed them; palette statistics | Chromatic pixels are 3–14% and the palette is near-neutral blue-grey. All 9 grayscale renders were inspected. Series are separated by marker shape and fill (circle, square, triangle, filled or open), line style and direct labels. Panels use light-grey fills. No information is carried by colour alone. | PASS |
| D09 | No colour references in captions | S5 | Search captions and notes for colour words | None found. The word "shaded" (Figure 5 note) is not a colour reference and the band is visible in grayscale. | PASS |
| D10 | Captions not included inside the figure file | S5 | OCR of the TIFFs for "Figure" or "Table" text | No "Figure" or "Table" token in any TIFF. Only panel headings and legends appear. | PASS |
| D11 | The images embedded in the DOCX are the submission TIFFs | Integrity | Pixel diff of each `word/media/imageN.png` against `Figure_N.tif` | Identical dimensions and max pixel difference 0 for all 9. | PASS |
| D12 | Reasonable number of images: IGI recommends at most 15 (images include figures and tables); contact the editor for more | S5 | Count captions | 9 figures + 8 tables = 17, which is above the stated maximum of 15. It is an advisory rule, and the 15.7k-word chapter is nearly double the 8,000-word reference size. Even so, the stated limit is exceeded and the editor was not shown to be consulted. | FAIL (advisory) |
| D13 | Permission for any third-party or copyrighted image or table; caption credit | S2, S5 | Visual review of all 9 figures; scan of captions and notes | All figures are original diagrams or charts of the authors' results. There are no logos, screenshots or photographs, and no credit lines. Table 1 compares published designs in the authors' own words with citations. Clearance of any reuse is an author attestation. | AUTHOR ACTION REQUIRED |
| D14 | No AI-generated or AI-altered figures (text-based graphs exempt) | S6 | Provenance, not readable from the TIFFs (no Software tag) | The plots look like script-generated charts. The author's removed disclosure said AI revised the graphics (see E01). Whether the diagrams (Figures 1–3) fall under the "text-based tables and graphs" exemption, and whether AI altered any figure, is for the author to attest. | AUTHOR ACTION REQUIRED |

## E. Integrity, policy and process

| ID | Requirement | Source | Verification method | Evidence | Status |
|---|---|---|---|---|---|
| E01 | AI assistance (analysis support or readability) permitted only with a disclosure statement above the References that names the tool and how it was used | S2, S6 | Search the DOCX for a disclosure and AI terms; look at repository evidence | The DOCX has no disclosure (no section above References and no AI terms). The repository shows AI use on the chapter: `chapter/humanization/` records 28 Phrasly blocks, 129 paragraphs and 11,454 words submitted, and `state.json` shows 228 requests. The earlier LaTeX source (parent of commit f582fa1) contained "AI Assistance Disclosure: OpenAI Codex assisted with editing… and revising manuscript graphics", and that commit removed it. AI-assisted text without a disclosure breaches the stated rule. | FAIL |
| E02 | AI generation of manuscripts or literature reviews is not accepted; only readability or analysis assistance | S2 | Process attestation | Heavy paraphrasing by an AI rewriter (E01) over most of the text. Whether any scientific or literature-review text was generated by AI rather than only reworded is an author attestation. | AUTHOR ACTION REQUIRED |
| E03 | Competing-interest statement mandatory for every chapter (after acknowledgments, before funding): "The authors of this publication declare there are no competing interests." or the specific statement | S6 | Search the DOCX | None present, and there are no acknowledgments or funding sections. Only the authors can truthfully supply it. Note that a co-author is also an editor (E07). | AUTHOR ACTION REQUIRED |
| E04 | Double-anonymized review: authors must not be identifiable from the file and must cite non-revealingly (editors must strip names and affiliations before review) | S1, S2, S6 | Search body text for names, affiliations and URLs | The title block gives three author names and two affiliations. The Reproducibility section gives `https://github.com/naslouby-salahe/ctk-android`, which names an author account (its public page is titled "naslouby-salahe/ctk-android"). The URL sits in the body text, so the editors' removal of names and affiliations would not cover it, and the reviewer-facing file is not anonymous. There are no self-citations. | FAIL |
| E05 | No identifying metadata properties | S6 (anonymity) | `docProps/core.xml` and `app.xml` | `dc:creator`, `lastModifiedBy`, subject, keywords and description are empty. `app.xml` has no Company or Manager. Only the title is set. No custom properties and no customXml. | PASS |
| E06 | No tracked changes or comments left in the manuscript | S2 (clean final) | `document.xml` and `settings.xml` search | 0 of `w:ins`, `w:del`, `w:moveFrom`, `*PrChange`, `commentRangeStart`, `w:vanish`, `w:trackRevisions`, `w:sdt`. There is no comments part and no footnotes part. | PASS |
| E07 | Editor as co-author: at most two chapters; if an editor co-authors, an editor who is not an author or an Editorial Advisory Board member must manage its review; the editor supplies a conflict-of-interest statement | S1, S6 | Compare the author list with the call editors | Mohamed Lachgar is a co-author and is one of the two book editors (S1). The second editor, Achbarou, is not an author, so the independent-handling route is available. Neither the review arrangement nor the statement is in the file. | AUTHOR ACTION REQUIRED |
| E08 | At most five authors | S6 | Author block | 3 authors. | PASS |
| E09 | Professional copy-editing before final submission (any provider) | S2, S3 | No proof can exist in the file | Nothing in the file or its properties shows a copy-edit. Final proofs allow typesetting changes only. | AUTHOR ACTION REQUIRED |
| E10 | Original, unpublished, not under simultaneous review; at least 80% new if revised; no more than 200 verbatim consecutive words | S2 | Attestation | The repository history contains an earlier manuscript and proposal (commit 0551505). Prior publication, preprints and parallel submissions cannot be checked from the file. | AUTHOR ACTION REQUIRED |
| E11 | Plagiarism and self-plagiarism free (IGI runs iThenticate) | S2, S6 | No similarity tool available | No iThenticate or equivalent run. | UNVERIFIED |
| E12 | Submission only through eEditorial Discovery as a .docx in Step 3 ("Manuscript/Chapter", primary), with TIFFs in Step 4 | S2, S3 | Format check only | The deliverable is a `.docx` (22 package parts, 1.5 MB) plus TIFFs. The upload and the marking as primary are author actions. | AUTHOR ACTION REQUIRED |
| E13 | Microsoft Word, written in English, within the book scope | S1, S2 | Format, language and topic review | Word `.docx` (compat mode 15, `themeFontLang` en-US). English text. The topic (Android malware detection, federated learning, privacy and security) matches S1 topics "malware detection" and "AI, ML in mobile security". | PASS |
| E14 | Author items: 100–150-word third-person bio, digital copyright agreement, affiliation, complete contact details | S3 | Not part of the manuscript | Not in the file. | AUTHOR ACTION REQUIRED |
| E15 | Book chapter authors serve as reviewers for 2–3 chapters | S2 | Commitment, not a file property | Not verifiable. | AUTHOR ACTION REQUIRED |
| E16 | Call timeline: proposal (1,000–2,000 words) due 2026-10-24; full chapter due 2027-01-16 | S1 | Calendar check against today (2026-12-12) | The proposal deadline has passed. Whether a proposal was submitted and accepted cannot be determined. The full-chapter deadline has not passed. | AUTHOR ACTION REQUIRED |
| E17 | Teaching notes (case studies only) | S2 | Chapter type | Not a case study. | NOT APPLICABLE |
| E18 | Pseudocode in Courier New, not in text boxes | S8 | Content check | No pseudocode in the chapter. | NOT APPLICABLE |
| E19 | Permission and release forms for photographs, interviews and external cases | S3 | Content check | No photographs, interviews or external cases. | NOT APPLICABLE |
| E20 | Acknowledgments and funding information | S6 | Content check | Both are optional (only the competing-interest statement is mandatory, E03). Neither is present. | NOT APPLICABLE |
| E21 | Published version uses IGI house style, which differs from APA 7 | S2 | Informational | No action for authors. | NOT APPLICABLE |

## Totals

Rows: 67. PASS 41, FAIL 4, NOT APPLICABLE 6, AUTHOR ACTION REQUIRED 12, UNVERIFIED 4.

- FAIL: B04 (two reference entries with volume and page order), D12 (17 images against the recommended 15), E01 (AI disclosure absent although the repository shows AI use), E04 (author-identifying file content: names plus an author-named GitHub URL).
- AUTHOR ACTION REQUIRED: B09, D13, D14, E02, E03, E07, E09, E10, E12, E14, E15, E16.
- UNVERIFIED: A02, A09, B08, E11.

## Certification statement

The chapter cannot be certified as fully submission-compliant. The DOCX and TIFFs meet the mechanical IGI requirements: length, title, abstract, headings, APA layout, caption, call-out and numbering rules, native tables and equations, and TIFF specifications. The remaining blockers are four FAIL rows and a set of author-only attestations and submissions that no file check can satisfy.

Most consequential:
1. E01: AI-assisted text without the required disclosure.
2. E04: author-identifying content for a double-anonymized review.
3. E03: no competing-interest statement, plus E07, the editor-as-co-author arrangement.

## Comparison with earlier reports (read after the findings above were fixed)

I read `compliance_c2_audit2b_c2e.md` only after finishing. Its 25 PASS, 11 AUTHOR ACTION, 1 UNVERIFIED and 4 N/A rows agree with mine on length, structure, figures, equations, metadata and tracked changes. I differ in four places:
- I rate the missing AI disclosure a FAIL on repository evidence (E01), not only an author action.
- I rate the GitHub URL and author block as a FAIL for double-anonymized review (E04).
- I rate the 17-image count a FAIL against the 15-image recommendation (D12).
- I found two APA volume-and-page order errors (B04), and I verified 30 of 31 references live (B07).
