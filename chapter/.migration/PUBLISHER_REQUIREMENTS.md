# Publisher requirements — IGI Global Scientific Publishing, book chapter
Call: *Advances in Mobile Application Privacy and Security* (call 10325). Verified 2026-12-12 by direct fetch (copies in `sources/`).
Sources: **CALL** = igi-global.com/publish/call-for-papers/call-details/10325 · **BYW** = .../contributor-resources/before-you-write/ (Books section; Journal/Encyclopedia rows deliberately ignored) · **IMG** = .../image-guide/ and image-guide.pdf · **APA-IGI** = .../apa-citation-guidelines · **POL** = .../book-editorial-policy · **CHK** = .../edited-book-author-checklist/ · **MATH** = public-publish/math-guide-2025.docx (created 2025-05-14).
Status key: M mandatory, R recommended, C conditional. Fmt = resolvable by formatting alone.

| ID | Requirement (exact / faithful) | Source | M/R/C | Fmt | Verification |
|---|---|---|---|---|---|
| R01 | Chapter ≥ **10,000 words, counting references and related readings** (call overrides generic 8,000 in BYW) | CALL, CHK | M | no | count words in DOCX |
| R02 | Submitted as Microsoft Word (.docx); LaTeX not accepted | BYW, CHK | M | yes | file type |
| R03 | Typewritten English; in scope; original (≥80% new, ≤200 consecutive verbatim words) | BYW | M | no | author declaration |
| R04 | APA 7th edition formatting | BYW | M | yes | style audit |
| R05 | Title ≤ 100 characters | BYW | M | yes | count |
| R06 | Subtitle (if any) ≤ 50 characters | BYW | M | yes | count |
| R07 | Title and subtitle in title case (first/last word capitalised; articles/prepositions/conjunctions <4 letters lowercase); not all-caps | BYW | M | yes | inspect |
| R08 | Abstract 100–150 words, third person | BYW | M | no | count + read |
| R09 | Headings follow APA 7 heading levels (OWL page cited; OWL/APA sites refused automated fetch, so levels taken from APA 7 Publication Manual §2.27: L1 centred bold title case; L2 flush-left bold title case; L3 flush-left bold italic title case; L4 indented bold title case, period, run-in; L5 indented bold italic, period, run-in) | BYW | M | yes | style audit — online check UNVERIFIED |
| R10 | Images follow Image Guide; figures supplied as **separate .tif files**; max 100 MB each | BYW, CHK | M | yes | tif metadata |
| R11 | Figure width 6.25 in (min) – 8.5 in (max) at 300 dpi | IMG | M | yes | tif metadata |
| R12 | Text inside figures ≥ 6 pt at that size (8–11 pt best) | IMG | M | yes | measure from vector source |
| R13 | Print is grayscale: figures must read in grayscale; captions must not refer to colour | IMG | M | partly | grayscale render + caption scan |
| R14 | Figure/table caption format `Figure 1. Caption here.`; caption in text above figure, **not inside the image file** | IMG | M | yes | inspect |
| R15 | Figures and tables numbered sequentially from 1; number in caption AND in TIFF file name | IMG | M | yes | check |
| R16 | Every figure and table called out by number in body; no "figure below"/"following table" directionality | BYW, IMG | M | no (text) | scan text |
| R17 | Tables may stay in the document; prefer made in Word (editable) | BYW, IMG | M/R | yes | native tables |
| R18 | Reasonable number of images: 5–8 for ~8,000 words, **not more than 15** (tables count as images) | IMG | R | no | count = 9 figures + 8 tables |
| R19 | Equations typed in Word if possible, else MathType; Word Equation Tools accepted; images/LaTeX/shape-drawn not allowed | BYW, CHK, MATH | M | yes | OMML inspection |
| R20 | Display equations numbered `(n)` right-aligned via tab, whole equation in one editor object, sequential | MATH | M | yes | inspect |
| R21 | Equation punctuation inside inline equation; Latin variables italic; TrueType fonts for symbols | MATH | R | yes | inspect |
| R22 | Pseudocode in Courier New with tabs, never in text boxes/tables | MATH | C (none present) | yes | N/A |
| R23 | In-text citations author–date (no bracketed numbers); every in-text source in reference list | BYW, APA-IGI | M | yes | citation audit |
| R24 | Reference list in APA 7; never "et al." in reference entries (>20 authors: first 19, ellipsis, last) | APA-IGI | M | yes | reference audit |
| R25 | Self-citation allowed if accompanied by higher diversity of other citations | BYW | R | no | count self-cites |
| R26 | Additional Reading: optional, ≤ 10 references, APA | BYW | optional | no | none supplied |
| R27 | Key Terms and Definitions: ≥ 7 terms, authors' own words, after references/additional reading, at end | BYW | M | no | count = 11 |
| R28 | Double-anonymised review (manuscript sent to reviewers without author identity; author data entered in eEditorial Discovery). IGI pages do not say how the file itself must be anonymised → **UNVERIFIED**; document metadata kept blank | CALL, BYW, POL | M | partly | metadata + title-block inspection |
| R29 | Professional copy-editing of the manuscript before final submission | BYW, CHK | M | no | author action |
| R30 | Disclose AI tool and usage with a written statement in the manuscript | POL | M (if AI used) | no | statement present in source ("AI Assistance Disclosure") |
| R31 | No AI-generated or AI-manipulated images | POL | M | no | figures are scripted plots (rebuild_figures.py) |
| R32 | Competing-interest statement mandatory before publication of accepted chapter; placed after acknowledgement, before funding info | POL | M (at acceptance) | no | absent from manuscript → author action |
| R33 | Permissions for third-party images (Image Permission Form) | BYW, IMG | C | no | figures are original; author to confirm |
| R34 | Author items (bio 100–150 words third person, copyright agreement, affiliation) entered in eEditorial Discovery, not in manuscript | CHK | M | no | author action |
| R35 | Submission through eEditorial Discovery only; revised-manuscript changes after acceptance limited | BYW, CHK | M | no | author action |
| R36 | Authors who use equations/figures/algorithms should explain purpose in text | CHK | R | no | read |
| R37 | Font, size, margins, line spacing, indentation, page numbers: **not specified by IGI** → APA 7 defaults used (Times New Roman 12 pt, 1 in margins, double-spaced, 0.5 in first-line indent, page number top right) | APA 7 | R | yes | style audit |
| R38 | Published typesetting uses IGI house style, not APA 7 exactly — manuscript appearance is not the final look | BYW | info | — | — |

Not applicable (journal/encyclopedia only): journal funding statement, bracketed-reference ban text, encyclopedia heading list, 70-char titles, teaching notes (case studies), data-set links (encouraged only).
