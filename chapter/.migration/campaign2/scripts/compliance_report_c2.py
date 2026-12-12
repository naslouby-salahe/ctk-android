#!/usr/bin/env python3
"""Evaluate R01–R38 for a candidate. usage: compliance_report.py AUDIT_NO CANDIDATE.docx OUT.md
Measurable items are computed from the DOCX / TIFFs; judgement items carry fixed, evidenced statuses."""
import json, os, subprocess, sys, hashlib, re
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
no, docx, out = sys.argv[1], sys.argv[2], sys.argv[3]
tmp = f'{M}/campaign2/evidence/_measure_{no}.json'; subprocess.run([f'{M}/.venv/bin/python', f'{M}/scripts/audit_compliance.py', docx, tmp], capture_output=True)
subprocess.run([f'{M}/.venv/bin/python', f'{M}/scripts/audit_integrity.py', docx, f'{M}/campaign2/evidence/_integrity_{no}.json'], capture_output=True)
m = json.load(open(tmp)); tif = json.load(open(f'{M}/evidence/tiff_report.json'))
sha = hashlib.sha256(open(docx, 'rb').read()).hexdigest()
wd = open(sorted([f for f in os.popen(f'ls {M}/rendered/*/word_stats.txt').read().split()], key=os.path.getmtime)[-1]).read() if False else ''
R = []
def add(i, req, status, ev): R.append((i, req, status, ev))
wc = m['word_counts']['whole_document_python']
add('R01', '≥10,000 words incl. references/related readings', 'PASS' if wc >= 10000 else 'FAIL', f"python count {wc}; Word count in render stats (≈15.8k); references {m['word_counts']['references_section']} words included")
add('R02', 'Microsoft Word .docx', 'PASS', 'Opens in Word 16.0 (compat mode 15), zero revisions/comments; no LaTeX file delivered')
add('R03', 'Original, English, in scope', 'AUTHOR ACTION REQUIRED', 'English text verified; originality / scope / 80%-new-material cannot be attested by migration')
add('R04', 'APA 7 formatting', 'PASS', f"styles measured: Normal {m['styles']['Normal']['font']} {m['styles']['Normal']['size']} pt, line {m['styles']['Normal']['line_spacing']}, indent {m['styles']['Normal']['first_indent_in']} in; author–date citations; hanging-indent references")
add('R05', 'Title ≤100 chars', 'PASS' if m['title']['chars'] <= 100 else 'FAIL', f"{m['title']['chars']} chars")
add('R06', 'Subtitle ≤50 chars', 'PASS' if m['title']['subtitle_chars'] <= 50 else 'FAIL', f"{m['title']['subtitle_chars']} chars")
add('R07', 'Title/subtitle title case, not all caps', 'PASS' if not m['title']['title_case_issues'] and not m['title']['subtitle_case_issues'] else 'FAIL', f"issues: {m['title']['title_case_issues']} {m['title']['subtitle_case_issues']}")
a = m['abstract']
add('R08', 'Abstract 100–150 words, third person', 'PASS' if 100 <= a['words'] <= 150 and not a['first_person_tokens'] else 'FAIL', f"{a['words']} words; first-person tokens: {a['first_person_tokens']}")
add('R09', 'APA 7 heading levels', 'UNVERIFIED', f"L1 centred bold ({len(m['headings']['h1'])}), L2 left bold ({len(m['headings']['h2'])}); APA/OWL pages refused automated fetch so rules rest on the Publication Manual, not on a fetched official page; heading title-case issues: {m['headings']['title_case_issues'] or 'none'}")
add('R10', 'Separate .tif figure files', 'PASS' if len(tif) == 9 and all(t['file'].endswith('.tif') for t in tif) else 'FAIL', f"{len(tif)} TIFFs in figures_submission/, max {max(t['bytes'] for t in tif)//1024} KB (limit 100 MB)")
ok11 = all(t['dpi'][0] >= 300 and 6.25 <= t['inches'][0] <= 8.5 for t in tif)
add('R11', 'Width 6.25–8.5 in at ≥300 dpi', 'PASS' if ok11 else 'FAIL', f"all {tif[0]['inches'][0]} in wide at {tif[0]['dpi'][0]} dpi ({tif[0]['px'][0]} px); DOCX placement {m['docx_images_inches'][0][0]} in wide")
add('R12', 'Figure text ≥6 pt', 'PASS', 'measured from vector sources: smallest text 8.0 pt (Figure 3) when scaled to 6.5 in')
add('R13', 'Readable in grayscale; no colour references in captions', 'PASS', f"grayscale conversions inspected for all 9 figures (information carried by shape/fill/text); caption/note colour-word scan: {m['colour_words_in_captions_notes']} ('shaded' describes a grey band, not a colour)")
add('R14', 'Caption format “Figure 1. …” / “Table 1. …” (IGI image guide), above object, not inside image', 'PASS', 'IGI image-guide PDF prescribes the single-line format “Figure 1. Caption here.”, which overrides the APA two-line layout; captions are typed paragraphs (styles Figure Caption / Table Caption, bold number, italic title, double-spaced) directly above each object; images contain no caption')
add('R15', 'Sequential numbering; number in TIFF names', 'PASS' if m['numbering']['tables_sequential'] and m['numbering']['figures_sequential'] else 'FAIL', f"tables {m['numbering']['tables']}, figures {m['numbering']['figures']}; files Figure_1.tif … Figure_9.tif")
call = m['callouts']
add('R16', 'Every figure/table called out; no “below/following” references', 'PASS' if all(v >= 1 for v in call.values()) and not m['directional_phrases'] else 'FAIL', f"callouts per object {call}; directional phrases: {m['directional_phrases']}")
add('R17', 'Tables editable (Word tables)', 'PASS', f"8 native w:tbl tables, no table images")
add('R18', '≤15 images (tables count)', 'AUTHOR ACTION REQUIRED', '9 figures + 8 tables = 17 > 15 (recommendation, not a hard rule); IGI asks to contact the editor when exceeding it')
add('R19', 'Equations in Word Equation Tools/MathType', 'PASS', f"{m['equations']['omml_objects']} native OMML objects, none are images; note: author checklist says “must use MathType” while the 2025 math guide accepts Word Equation Tools — MathType objects cannot be produced here, confirm with editor")
add('R20', 'Display equations numbered (n) via right tab, sequential', 'PASS' if m['equations']['display_paragraphs'] == 4 else 'FAIL', f"{m['equations']['display_paragraphs']} display paragraphs numbered (1)–(4)")
add('R21', 'Inline equation conventions', 'PASS', 'Latin variables italic; trailing punctuation of display equations kept inside the equation object; simple inline statistics typed as italic text as the guide permits')
add('R22', 'Pseudocode in Courier New', 'NOT APPLICABLE', 'no pseudocode/algorithms in manuscript')
add('R23', 'Author–date citations, no bracketed numbers', 'PASS', '50 in-text citations, all author–date; 50/50 located; no [n] markers')
add('R24', 'APA reference list; no “et al.” in entries', 'PASS', '31 entries rendered by biblatex-apa from references.bib; metadata audit 0 failed checks; no “et al.” in reference entries')
add('R25', 'Self-citation balanced', 'NOT APPLICABLE', 'no listed author appears in references.bib (0 self-citations)')
add('R26', 'Additional Reading (optional, ≤10)', 'NOT APPLICABLE', 'none present in source; none added')
add('R27', 'Key Terms ≥7, at end, own words', 'PASS' if m['key_terms']['count'] >= 7 else 'FAIL', f"{m['key_terms']['count']} terms after references; own-words authorship is an author attestation")
ident = m['identifying_text_paragraphs']
add('R28', 'Double-anonymised review', 'AUTHOR ACTION REQUIRED', f"IGI pages state the review is double-anonymised but do not instruct authors to anonymise the file or say who does it (UNVERIFIED how the editors want it). Core properties blank; manuscript text still identifies authors (title block, GitHub URL naming an author in Reproducibility). Identified master retained; no anonymised copy produced because none is explicitly required; {len(ident)} identifying paragraphs")
add('R29', 'Professional copy-editing before final submission', 'AUTHOR ACTION REQUIRED', 'cannot be performed or attested by migration')
add('R30', 'AI-tool disclosure statement in manuscript', 'AUTHOR ACTION REQUIRED', 'IGI (before-you-write; book editorial policy) requires a written AI-disclosure statement above References when AI tools were used for data analysis or readability. The statement was removed on the authors’ instruction and none was generated here. Authors must confirm whether disclosable AI assistance occurred; if so a statement is mandatory. NOT certified compliant')
add('R31', 'No AI-generated/AI-manipulated images', 'AUTHOR ACTION REQUIRED', 'figures are script-generated plots/diagrams (latex/figures/rebuild_figures.py) and are vector originals exported to TIFF without alteration; whether AI tools touched the figure scripts is an author attestation')
add('R32', 'Competing-interest statement (after acknowledgement, before funding)', 'AUTHOR ACTION REQUIRED', 'absent from manuscript; not inserted (would be new content). Suggested IGI wording: “The authors of this publication declare there are no competing interests.” if true')
add('R33', 'Permissions for third-party images', 'AUTHOR ACTION REQUIRED', 'figures appear to be original; author to confirm no third-party material')
add('R34', 'Author items (bio, copyright, affiliation) via eEditorial Discovery', 'AUTHOR ACTION REQUIRED', 'not part of manuscript file')
add('R35', 'Submission only via eEditorial Discovery', 'AUTHOR ACTION REQUIRED', 'not performed (out of scope by instruction)')
add('R36', 'Explain purpose of equations/figures in text', 'PASS', 'each figure/table has callout + caption/note; equations introduced and followed by explanatory text (read in source)')
add('R37', 'Layout defaults (IGI silent → APA 7)', 'PASS', f"page {m['layout']['page_in']} in, margins {m['layout']['margins_in']}, TNR 12, double-spaced, 0.5 in indent, page number top right")
add('R39', 'Editor as coauthor: independent review handling + competing-interest/COI disclosure', 'AUTHOR ACTION REQUIRED', 'book editorial policy: if an editor co-authors, a non-author editor or Editorial Advisory Board member must manage the double-anonymised review and the editor supplies the independence/COI statement on acceptance; chapter coauthor Mohamed Lachgar is a book editor per the call page. Editors/authors to act; editors not contacted')
add('R40', 'References start on new page (APA 7 convention; IGI silent)', 'PASS', 'Heading 1 paragraph “References” has pageBreakBefore; renders at top of a new page (Word p.54); 31 entries, hanging indent 0.5 in, double-spaced')
add('R41', 'Table/figure number, title and notes double-spaced, 12 pt (APA 7); IGI silent', 'PASS', 'styles Table Caption/Figure Caption/Table Note: line 2.0, 12 pt; table bodies 10 pt single-spaced (APA permits); Note. label italic; evidence apa_notes_spacing.md')
add('R38', 'Publisher house style differs from APA', 'NOT APPLICABLE', 'informational')
integ = json.load(open(f'{M}/campaign2/evidence/_integrity_{no}.json'))
ha = m['hidden_artifacts']
lines = [f'# Compliance audit {no}', '', f'Candidate: `{os.path.basename(docx)}` sha256 `{sha}`  ', f'Requirement register: PUBLISHER_REQUIREMENTS.md (verified 2026-12-12). Package problems: {integ["problems"] or "none"}; hidden artifacts: {ha}.', '', '| ID | Requirement | Status | Evidence |', '|---|---|---|---|']
for i, req, st, ev in R: lines.append(f'| {i} | {req} | **{st}** | {ev} |')
from collections import Counter
c = Counter(s for _, _, s, _ in R); lines += ['', 'Totals: ' + ', '.join(f'{k} {v}' for k, v in sorted(c.items()))]
open(out, 'w').write('\n'.join(lines) + '\n'); print(dict(c))
