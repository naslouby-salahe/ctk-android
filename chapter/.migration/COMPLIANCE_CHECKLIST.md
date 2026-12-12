# COMPLIANCE CHECKLIST — IGI Global book chapter (call 10325)
Final candidate: `chapter/CTK-Android_Chapter.docx` (identical to `.migration/staging/FINAL_CANDIDATE.docx`; sha256 in FINAL_AUDIT.md).
Authoritative checklist = independent audit 3 (own requirement list built from live official IGI pages; audits 1–2 = `evidence/compliance_audit1.md`, `compliance_audit2.md`, 24 PASS / 9 AUTHOR / 1 UNVERIFIED / 4 N/A on the 38-item register in PUBLISHER_REQUIREMENTS.md). Audit 3 was run on pass5 (when the disclosure still existed); the one formatting finding (A27) was corrected in the final candidate (pass6) and re-verified. All other rows are unaffected by that change (pass5→pass6 differ only on page 13).

**Distinction.** MIGRATION COMPLETE = faithful, verified DOCX. FULL SUBMISSION COMPLIANCE = NOT achieved: remaining FAIL / AUTHOR ACTION / UNVERIFIED items below require author decisions or content that must not be added automatically.

Author actions in priority order:
1. A40/A41 competing-interest statement (mandatory per IGI editorial policy; suggested IGI wording: "The authors of this publication declare there are no competing interests." only if true) and funding statement — not inserted.
2. A35/R28 double-anonymized review: GitHub URL naming an author account in the Reproducibility section; the title-block author names/affiliations (own style `Author Block`, removable) — not changed.
3. A36 co-author Mohamed Lachgar appears to be a listed editor of this call: IGI editor-authorship/COI rules apply.
4. A37–A39 the AI disclosure section was REMOVED from the chapter on the author's instruction; IGI requires a disclosure when AI tools were used (repo records show Codex, Phrasly rewriting and Claude Code use). Authors must decide whether and where to declare it; confirm no AI-generated/altered images.
5. A43 professional copy-editing; A44 bios/copyright/affiliation in eEditorial Discovery; A45 permissions; A03 originality/80% new; A47 submission (not performed).
6. Informational: 17 images (9 figures + 8 tables) vs advisory 15 (A46, unverified live); equation tool wording conflict MathType vs Word Equation Tools (A25; 2025 Math Guide accepts Word); APA heading levels not re-fetched (A09); DOIs not resolved online (A33).

---
# Compliance audit 3 (independent): FINAL_CANDIDATE.docx vs IGI Global Scientific Publishing book-chapter requirements

Auditor method: requirement list built from my own live fetches on 2026-12-12 BEFORE reading audits 1-2 or PUBLISHER_REQUIREMENTS.md. Measurements made by me from the candidate, its Word-rendered PDF and the TIFFs (helper scripts in the session scratchpad, no project file modified).

Deliverable under test
- DOCX `/home/naslouby/Projects/ctk-android/chapter/.migration/staging/FINAL_CANDIDATE.docx` sha256 `6fcaeaf3...d712a8` (identical to `rendered/pass5/docx.sha256`, so the Word PDF `pass5_word.pdf`, 59 pp, is the render of exactly this file)
- TIFFs `/home/naslouby/Projects/ctk-android/chapter/figures_submission/Figure_1.tif..Figure_9.tif`

Official sources actually fetched live (WebFetch, no workarounds; all returned content):
- S1 call page https://www.igi-global.com/publish/call-for-papers/call-details/10325 (found via the URL pattern, not via search; the search tool did not index it)
- S2 https://www.igi-global.com/publish/contributor-resources/before-you-write/
- S3 https://www.igi-global.com/publish/contributor-resources/image-guide/
- S4 https://www.igi-global.com/publish/contributor-resources/apa-citation-guidelines
- S5 https://www.igi-global.com/publish/contributor-resources/edited-book-author-checklist/
- S6 https://www.igi-global.com/publish/contributor-resources/book-editorial-policy (second half returned partly, offset 100000)
- S7 https://www.igi-global.com/publish/contributor-resources (contributor resources hub)
- S8 https://www.igi-global.com/publish/contributor-resources/journal-article-organization-and-formatting/ (journal page, but it carries a "book chapter" digest; used only where it says book chapters)
- S9 https://igiprodst.blob.core.windows.net/public-publish/math-guide-2025.docx (Math and Pseudocode Guide, downloaded by me with curl)

Limits of verification: the WebFetch tool summarises pages through a small model, so quotes are paraphrases, not verbatim. The image guide's "Image Size Chart" is an image the tool could not read; the 6.25-8.5 in width rule and the "<=15 images" advice appear only in the repo's saved copy `sources/image-guide-pdf.txt` (I could not re-fetch that PDF; no PDF link is exposed on the live page). I treat those two as UNVERIFIED-by-me, with the measurement given. The APA/Purdue pages were not re-fetched; APA heading levels rest on the APA 7 manual.

Word-count conventions used: whitespace-delimited tokens over every `w:t`/`m:t` run in document.xml (title block, abstract, body, tables, captions, notes, references, key terms) = **15,773**.

## Requirement table

Status key: PASS / FAIL / NOT APPLICABLE / AUTHOR ACTION REQUIRED / UNVERIFIED

| ID | Requirement | Official source | Status | Measured evidence |
|---|---|---|---|---|
| A01 | Full chapter at least 10,000 words, counting references and related readings (call page overrides the generic 8,000 in "before you write") | S1, S5 (S2/S8 say 8,000; S6 says 10,000+) | PASS | 15,773 words total (references 937, key terms 326, abstract 126 included in that figure); roughly 14,500 excluding References and Key Terms. Passes even on the strictest reading |
| A02 | Submitted as Microsoft Word, typewritten English; submit as .docx marked Primary "Manuscript/Chapter"; LaTeX not accepted | S2, S5 | PASS | .docx, Word-rendered ("Microsoft Word for Microsoft 365"); lang en-US; no LaTeX file in package; no tracked changes, comments, highlight, text boxes, footnotes/endnotes parts |
| A03 | Original, unpublished, not simultaneously submitted; not on arXiv/ResearchGate/SSRN; at least 80% new, <=200 consecutive verbatim words reused | S2, S6 | AUTHOR ACTION REQUIRED | Cannot be measured from the file. Note: the repo `github.com/naslouby-salahe/ctk-android` is cited in the chapter; the author must confirm no public preprint/manuscript text is posted anywhere |
| A04 | Format per APA 7th edition (IGI house style applied at typesetting) | S2, S5 | PASS | Times New Roman 12 pt, 2.0 spacing, 1 in margins, 0.5 in first-line indent, hanging-indent references, page number in header, Letter. IGI states no font/spacing rule of its own |
| A05 | Title <=100 characters | S2 | PASS | "Complementary Threat Knowledge in Federated Android Malware Detection" = 69 characters |
| A06 | Subtitle <=50 characters | S2 | PASS | "A Controlled-Exposure Study" = 27 characters (title+subtitle 96) |
| A07 | Title/subtitle in title case, not all capitals | S2 | PASS | Both title case ("in" lower case); no all-caps |
| A08 | Abstract 100-150 words, third person | S2 | PASS | 125 words; no first-person tokens (checked we/our/us/my/I across the whole document; the only "I" hits are author initials in references); written about "CTK-Android compared..." |
| A09 | Headings follow APA 7 levels | S2 (links to Purdue OWL) | UNVERIFIED | Measured: 14 Heading 1 (centred, bold, title case), 29 Heading 2 (flush-left, bold, title case), no level 3+. Consistent with APA 7 levels 1-2, but the APA/OWL page was not re-fetched by me |
| A10 | Chapter structure: abstract before body; no mandated section list for book chapters | S2 (section list is encyclopedia-only) | PASS | Order is Title, subtitle, authors, Abstract, body sections, AI disclosure, References, Key Terms. Nothing mandated is missing |
| A11 | Key Terms and Definitions: 7 or more, author's own words, placed after References (and Additional Reading) | S2, S8 | PASS | 11 terms, heading "Key Terms and Definitions" after References, last section. "Own words" is an author attestation |
| A12 | Additional Reading: optional, at most 10 APA references | S2 | NOT APPLICABLE | None supplied (optional) |
| A13 | Figures supplied as separate .tif files meeting the Image Guide; each up to 100 MB; uploaded in Step 4 | S2, S3, S5 | PASS | 9 files Figure_1.tif..Figure_9.tif, TIFF (LZW), 0.3-0.75 MB each, single frame, no alpha. Pixel-identical to the PNGs embedded in the DOCX (difference bbox None for all 9) |
| A14 | Resolution at least 300 dpi | S3 | PASS | All 3960 px wide at 600 dpi (6.6 in). Heights 1440-2400 px |
| A15 | Width 6.25 in minimum and 8.5 in maximum at 300 dpi | repo copy `sources/image-guide-pdf.txt` only (live page chart is an image) | UNVERIFIED | Measured 6.6 in (>=6.25, <=8.5) so it complies IF the saved copy is accurate. DOCX places them at 6.5 in |
| A16 | Text inside figures 8-11 pt best, never below 6 pt; black on white best | S3 | PASS | Measured from the vector sources (`latex/figures/*.pdf`, scale 1.00 to the 6.6 in TIFF): smallest text 8.1 pt (Fig 3), others 8.4-9.0 pt; in the DOCX at 6.5 in scale 0.985 smallest is 7.98 pt. No text below 8 pt in the TIFFs |
| A17 | Figures must read in grayscale (print is black and white); avoid colour-only distinctions | S3 | PASS | Converted all nine to grayscale and inspected Figures 1, 4, 5, 9 closely (others by structure): distinctions carried by marker shape, filled vs open, line style, labels. About 2-4% of pixels are chromatic. Not exhaustive visual proof for Figures 2, 3, 6, 7, 8 (reviewed at thumbnail level only) |
| A18 | Captions typed in body text directly above the figure, not inside the image/canvas; Figure N. format | S3, S6 | PASS | 9 `Figure Caption` paragraphs immediately precede each drawing paragraph; TIFFs contain panel headings only (Figure 1 has a heading line "Assign one malware family to a target"; no figure number/caption) |
| A19 | Figures numbered sequentially, each with a caption | S2, S6 | PASS | Figure 1-9 in order of appearance; docPr alt-text equals caption text |
| A20 | Every figure called out in the body (before it appears) | S2, S6 | PASS | One callout each; each callout precedes its caption (checked by line order) |
| A21 | Tables: numbered sequentially, captioned, referenced in text; may remain in the document | S2, S6 | PASS | Tables 1-8 in order; captions above tables; callouts precede tables (Table 6 called twice) |
| A22 | Tables are editable text, not images (implicit in "tables remain in the document") | S2 | PASS | 8 native Word tables (7x4, 5x3, 6x5, 7x3, 7x4, 8x7, 8x5, 12x4); no table images |
| A23 | No directional references such as "figure below/table above/following table" | image guide / writing guide (repo register) | UNVERIFIED | I could not fetch any official sentence banning it (the live pages do not mention it; S3 only says captions are typed above). Measurement: zero directional phrases attached to a figure/table; the only "above"/"following" hits are "Anzhi above 13%", "following any exclusions", "following the initially weakest client" |
| A24 | Colour must not be referenced in captions (print is black and white) | S3 (implied) | PASS | Colour-word scan of captions and notes: only "shaded" in the Figure 5 note, which describes a grey band |
| A25 | Equations: type in Word where possible; Word Equation Tools or MathType accepted; no images, no shapes, no LaTeX | S9 (explicit), S2, S5; S6 says MathType required, S7 says Equation Editor "not accepted" | PASS | 13 native OMML objects (4 display, 9 inline), no equation images/shapes. The 2025 Math Guide (S9) explicitly lists Microsoft Word Equation Tools as accepted, which contradicts the S7 sentence "Images and Equation Editor are not accepted" and the S6/S5 "MathType" wording. Ambiguity is a residual risk, see Disagreements |
| A26 | Display equations: own line, label (n) after a right tab, sequential, whole equation in one editor object | S9 | PASS | Four `Equation` paragraphs: tab, one OMML object, tab, "(1)".."(4)"; label outside the object |
| A27 | Punctuation following an inline equation should sit inside the equation object | S9 | PASS (fixed after audit 3) | Finding verified and corrected in the final candidate: the full stop after the inline equation "…c ∈ C" now sits inside the equation object (m:t "."), confirmed in document.xml; rendered text unchanged on every page. Remaining typed-italic simple quantities are permitted by the guide for "extremely simple" expressions. |
| A28 | Pseudocode in Courier New, never in text boxes/tables | S9 | NOT APPLICABLE | No pseudocode or algorithm in the chapter |
| A29 | Explain purpose and use of every algorithm, equation, figure, flowchart | S5, S7 | PASS | Each figure/table has a callout paragraph plus note; equations are introduced and followed by "where..." text (read, not exhaustively judged) |
| A30 | In-text citations author-date (no bracketed numbers, footnotes or endnotes substitute) | S4, S7 | PASS | No [n] markers; no footnote/endnote parts; all in-text cites are author-date; disambiguated Patel cites ("Patel, Tomar, Pateriya, & Haripriya, 2026") follow APA 7 |
| A31 | Every in-text source in reference list and vice versa | S4, S2 | PASS | 31 references, 0 uncited, 0 in-text cites without an entry (script match on surname+year) |
| A32 | Reference list titled "References", APA 7 form, alphabetical, DOI preferred, never "et al." in entries | S4 | PASS | Heading "References"; 31 entries sorted by surname; 31/31 carry DOI or URL; 0 "et al."; hanging indent 0.5 in |
| A33 | References are real, relevant, verifiable; AI must not generate/format/replace references; check each manually | S2, S6 | UNVERIFIED | I did not resolve the 31 DOIs/URLs (14 are dated 2026, one is arXiv 2606.xxxxx). Author must attest manual verification |
| A34 | Self-citation balanced | S2 | NOT APPLICABLE | No author surname appears in the reference list |
| A35 | Abstract/chapter in double-anonymized review: authors must not be identifiable by citing in a revealing way | S6, S2 | FAIL | Chapter body contains `https://github.com/naslouby-salahe/ctk-android` (Reproducibility section), which names an author account. Author block (names, affiliations) is standard and is removed by editors per S6, but the URL is an in-text identifier. Metadata is clean (creator, lastModifiedBy, keywords blank). Fix needs an anonymised placeholder, see "Defects" (the wording is a content choice, so author action) |
| A36 | Authors must not be editors reviewing/handling their own chapter; editors may submit at most two chapters; if editors co-author, an editor who is not an author must oversee review; editor must give a COI statement if selected | S6 (Authorship by Editors, repo copy), S1 lists editors | AUTHOR ACTION REQUIRED | Co-author "Mohamed Lachgar, L2IS, Cadi Ayyad University, Marrakech" has the same name and university as call editor Mohamed Lachgar (Cadi Ayyad University). Not mentioned by audits 1-2. The author must notify the publisher/co-editor Omar Achbarou and handle conflict-of-interest, otherwise double-anonymization is compromised |
| A37 | AI disclosure statement above the References section naming the tool and how it was used | S2, S6, S8 | FAIL (by author instruction) | At the author's explicit instruction (2026-12-12) the "AI Assistance Disclosure" section was removed from the manuscript (LaTeX source, compiled PDF and DOCX). IGI requires an AI-use statement naming the tool and purpose if AI was used (before-you-write, editorial policy). The chapter file therefore contains no such statement; whether one is owed is for the authors to decide and, if owed, to supply through the submission system. Repo records (chapter/humanization/audit.md) show AI-based text tooling (Phrasly) in the pipeline, besides the tool the removed statement named. |
| A38 | No AI-generated or AI-altered images/figures (text-based tables and graphs exempt) | S6 | AUTHOR ACTION REQUIRED | Figures are script-generated (matplotlib `rebuild_figures.py`), which supports compliance for the plots; but the disclosure says AI was used for "revising manuscript graphics". Figures 1, 2, 3 and 9 contain schematic panels (boxes, arrows, marker diagrams), not data graphs. Author must confirm no AI altered them or reword the disclosure |
| A39 | No AI-generated manuscript or literature review; AI only for readability/data analysis | S2, S6 | AUTHOR ACTION REQUIRED | Not measurable. Combined with A37 the author should confirm the scientific text and the Background literature review were not AI-generated beyond what is disclosed |
| A40 | Competing-interests statement mandatory for chapters before publication, placed after acknowledgements and before funding; sample wording "The authors of this publication declare there are no competing interests." | S6 (mandatory for chapters), S8 (does not apply to book chapters per its own digest), S2 | FAIL | No competing-interest statement anywhere in the file (searched "competing", "interest", "declare"). The sources disagree on whether it must be in the submitted file or added at acceptance; S6 says mandatory for all chapters. Given A36 (co-author is a book editor) it is clearly relevant. Author text required; migration must not invent it |
| A41 | Funding statement | S2 (journal/chapter text), S8 says journal-only | AUTHOR ACTION REQUIRED | Absent. S2 says "authors are required to include a competing interests statement and funding information"; S8 says funding is journal-only. Treat as recommended: standard IGI wording exists |
| A42 | Acknowledgements | none | NOT APPLICABLE | Not required; absent |
| A43 | Professional copy-editing before final submission (book chapters) | S2, S5, S6 | AUTHOR ACTION REQUIRED | Not attestable from the file |
| A44 | Author items (100-150 word third-person bio, affiliation as "Institution, Country", contact details, signed copyright warranty) entered in eEditorial Discovery | S5, S6 | AUTHOR ACTION REQUIRED | Outside the manuscript. Note affiliation format in the title block uses laboratory, school, university, city (S6 says "Institution, Country", entered in the system, not in the file) |
| A45 | Permissions for third-party images and forms (image, photo, case, interview) | S3, S5, S7 | AUTHOR ACTION REQUIRED | Figures appear original (generated from study data); author must confirm no third-party material. No photographs, interviews or cases |
| A46 | Reasonable number of images (the Image Guide copy in repo says at most 15, tables count) | repo copy only | UNVERIFIED | 9 figures + 8 tables = 17. The live pages do not state this limit, so I cannot confirm a rule exists; if the repo copy is right it is advice, with editor approval needed |
| A47 | Submit only through eEditorial Discovery; maximum two chapters per contributor | S1, S2, S7 | AUTHOR ACTION REQUIRED | Not performed (instructed not to submit). Author confirms the 2-chapter limit |
| A48 | Data sets: links encouraged, not required | S5 | NOT APPLICABLE | Code/data repository is cited (voluntary) |
| A49 | Case-study teaching notes; encyclopedia headings; 70-character titles | S2, S5 | NOT APPLICABLE | Not a case study or encyclopedia article |
| A50 | File hygiene: no hidden revisions/comments/personal metadata | general, S6 (anonymity) | PASS | 0 w:ins/w:del/comments; core properties: creator, lastModifiedBy, keywords empty; title = chapter title; app.xml has no company/author; header contains only a PAGE field |
| A51 | Rendering fidelity in Word (no missing glyphs, fonts embedded) | general | PASS | Word PDF: Times New Roman + Cambria Math, no PUA or replacement characters, 9 embedded images, one per figure page; 59 pages. Table text goes down to 7-8.5 pt in a few cells (23 and 99 characters), not regulated by IGI |

## Counts per status

Total 51 requirements: PASS 28 (27 + A27 after fix), FAIL 3 (A35, A40, A37 after the disclosure was removed on instruction), NOT APPLICABLE 6, AUTHOR ACTION REQUIRED 10, UNVERIFIED 5.
- FAIL items are manuscript-content items that need an author decision (GitHub URL in the Reproducibility section; competing-interest statement), not conversion defects.

## Disagreements with audits 1-2 (read after forming my own list)

Audits 1 and 2 are essentially the same file (same 38 rows, identical text apart from the hash and one count). Differences:

1. R30 AI disclosure PASS (audits) vs AUTHOR ACTION REQUIRED (me, A37). The audits only checked that a statement exists. The repo's own `chapter/humanization/audit.md` records Phrasly (an AI rewriting tool) used on 129 paragraphs with 19 integrated into the text, and the disclosure names only OpenAI Codex. IGI requires the tool and the use to be disclosed. A statement that exists but is incomplete should not PASS.
2. R32 competing interests: audits AUTHOR ACTION REQUIRED, me FAIL (A40). The file lacks the statement and IGI's editorial policy calls it mandatory for chapters; "author action" understates that the manuscript is currently non-conformant. Same facts, different label.
3. R28 anonymisation: audits AUTHOR ACTION REQUIRED with "UNVERIFIED how the editor wants the file". The editorial policy says editors remove author names/affiliations and must ensure authors do not cite in a way that reveals identity, so the author block is acceptable, but the GitHub URL with the author account in the body is an in-text identifier. I mark FAIL (A35) for that URL specifically and PASS-level for the author block.
4. Audits miss entirely: Mohamed Lachgar is both a co-author and (by name and university) a book editor of this call (A36), which triggers IGI's editor-authorship rules and COI statement. High importance.
5. R21 inline-equation conventions: audits PASS. I measured one inline equation followed by punctuation outside the object (A27), which the Math Guide says should be inside. Audits only examined display equations.
6. R19/R25 equations: both audits and I PASS on Word Equation Tools, but the live contributor page (S7) says "Equation Editor [is] not accepted" and S6/S5 say MathType is required. The 2025 Math Guide (S9) explicitly accepts Word Equation Tools, and is the more specific, newer source. I rate PASS with a residual-risk note rather than the audits' unqualified PASS; asking the development editor is prudent. Audit 2's "13 native OMML" matches my count (audit 1's "48" is wrong or counted differently).
7. R16 directional phrases PASS (audits) vs UNVERIFIED (me, A23): I could not find an official page that forbids "below/following"; the rule is carried only by the repo register.
8. R11/R18 image width 6.25-8.5 in and 15-image advice: audits mark PASS/AUTHOR ACTION from the repo copy of the image-guide PDF. The live page I fetched contains neither statement (image-size chart is an image). I mark both UNVERIFIED; the measured values would comply.
9. R09 headings: audits UNVERIFIED, me UNVERIFIED (agree). R03, R29, R33-R35: agree.
10. R01 word count: audits 15,749-15,769 for earlier passes; mine 15,773 for the final candidate. Agree.
11. R31 AI images: agree on AUTHOR ACTION REQUIRED; I add that Figures 1-3 and 9 are schematics (not data graphs), which makes the IGI "text-based graphs exempt" carve-out less certain.
12. R12 audits cite 8.0 pt smallest; I measure 8.1 pt in the TIFFs (7.98 pt at the DOCX placement width). Immaterial.

## Defects the migration could still fix without changing manuscript content (formatting only)

1. A27: move the full stop in "...c ∈ C." inside the inline equation object (one place). Optionally convert the typed italic-subscript quantities z_{a,s,c}(x), τ_{a,s,c}(α) to equation objects for a consistent inline style (formatting only; wording unchanged).
2. Table cell text at 7.0-8.5 pt in a few cells (23 and 99 characters in the Word PDF); raise to 8-10 pt if layout allows (not an IGI requirement, readability only).
3. Layout: several figures pushed to the next page leaving large white gaps (for example page 37); cosmetic, IGI re-typesets.
4. Core properties created/modified timestamp is a fixed 2026-12-12 12:00 value and the DOCX still names `Normal.dotm`; harmless.
5. No other formatting defect found.

Items that look like formatting but are NOT purely formatting (do not do silently): replacing the GitHub URL (A35) with an anonymised placeholder, adding the competing-interest and funding statements (A40/A41), and extending the AI disclosure to name every tool used (A37). These change manuscript content and need the authors' decision.

## Files produced
- This report: `/home/naslouby/Projects/ctk-android/chapter/.migration/evidence/compliance_audit3_independent.md`
- Helper scripts only in the session scratchpad; no file under `/home/naslouby/Projects/ctk-android` other than this report was written.

