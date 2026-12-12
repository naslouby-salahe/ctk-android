#!/usr/bin/env python3
"""Measurable compliance checks computed from the actual DOCX. usage: audit_compliance.py DOCX OUT.json"""
import json, re, sys, zipfile, hashlib, unicodedata
from docx import Document
from docx.shared import Emu
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
MN = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
p = sys.argv[1]; doc = Document(p); z = zipfile.ZipFile(p)
styles = {s.style_id: s.name for s in doc.styles}
paras = []
for el in doc.element.body.iter(W + 'p'):
    sid = el.find(f'{W}pPr/{W}pStyle'); nm = styles.get(sid.get(W + 'val')) if sid is not None else 'Normal'
    txt = ''.join((t.text or '') for t in el.iter() if t.tag in (W + 't', MN + 't'))
    paras.append((nm, txt))
def words(t): return len(re.findall(r"\S+", t))
res = {'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest()}
title = [t for n, t in paras if n == 'Title'][0]; sub = [t for n, t in paras if n == 'Subtitle'][0]
res['title'] = {'text': title, 'chars': len(title), 'subtitle': sub, 'subtitle_chars': len(sub)}
SMALL = {'a', 'an', 'the', 'and', 'but', 'or', 'nor', 'for', 'so', 'yet', 'at', 'by', 'in', 'of', 'on', 'to', 'up', 'as', 'per', 'via', 'off', 'out', 'with', 'from', 'into', 'over', 'than'}
def title_case_issues(t):
    ws = t.replace('-', '- ').split(); bad = []
    for i, w in enumerate(ws):
        core = re.sub(r'[^A-Za-z]', '', w)
        if not core: continue
        first_last = i == 0 or i == len(ws) - 1
        low = core.lower()
        if first_last or len(core) >= 4 or low not in SMALL:
            if not core[0].isupper(): bad.append(w)
        elif core[0].isupper() and not first_last and low in SMALL and len(core) < 4 and not w.endswith('-'): bad.append(w + ' (should be lowercase)')
    return bad
res['title']['title_case_issues'] = title_case_issues(title); res['title']['subtitle_case_issues'] = title_case_issues(sub)
ab_i = [i for i, (n, t) in enumerate(paras) if n == 'Heading 1' and t == 'Abstract'][0]
ab = paras[ab_i + 1][1]
res['abstract'] = {'words': words(ab), 'first_person_tokens': re.findall(r"\b(we|our|ours|us|I|my|me)\b", ab, flags=re.I)}
heads = [(n, t) for n, t in paras if n.startswith('Heading')]
res['headings'] = {'h1': [t for n, t in heads if n == 'Heading 1'], 'h2': [t for n, t in heads if n == 'Heading 2'],
                   'title_case_issues': {t: title_case_issues(t) for n, t in heads if title_case_issues(t)}}
ref_i = [i for i, (n, t) in enumerate(paras) if n == 'Heading 1' and t == 'References'][0]
kt_i = [i for i, (n, t) in enumerate(paras) if n == 'Heading 1' and t == 'Key Terms and Definitions'][0]
total = sum(words(t) for n, t in paras if n not in ('Header',))
refw = sum(words(t) for n, t in paras[ref_i:kt_i]); ktw = sum(words(t) for n, t in paras[kt_i:])
tbl_w = 0
for tbl in doc.element.body.iter(W + 'tbl'):
    tbl_w += sum(words(''.join(t.text or '' for t in pp.iter() if t.tag in (W + 't', MN + 't'))) for pp in tbl.iter(W + 'p'))
res['word_counts'] = {'whole_document_python': total, 'references_section': refw, 'key_terms_section': ktw, 'abstract': words(ab), 'table_cell_words(included in whole)': tbl_w, 'ig_minimum_with_references_and_related_readings': 10000}
res['key_terms'] = {'count': sum(1 for n, t in paras[kt_i + 1:] if n == 'Body Text No Indent'), 'minimum': 7}
# callouts and directional language
body = '\n'.join(t for n, t in paras if n not in ('Reference', 'Table Caption', 'Figure Caption', 'Table Note', 'Header'))
tabs = sorted({int(m) for n, t in paras if n == 'Table Caption' for m in re.findall(r'^Table (\d+)\.', t)}); figs = sorted({int(m) for n, t in paras if n == 'Figure Caption' for m in re.findall(r'^Figure (\d+)\.', t)})
res['numbering'] = {'tables': tabs, 'figures': figs, 'tables_sequential': tabs == list(range(1, len(tabs) + 1)), 'figures_sequential': figs == list(range(1, len(figs) + 1))}
res['callouts'] = {f'Table {n}': len(re.findall(rf'Tables?\s+(?:[\d–\-, and]*\b)?{n}\b', body)) for n in tabs}
res['callouts'].update({f'Figure {n}': len(re.findall(rf'Figures?\s+(?:[\d–\-, and]*\b)?{n}\b', body)) for n in figs})
res['directional_phrases'] = re.findall(r'(?i)\b(?:the )?(?:following|above|below) (?:table|figure|tables|figures)\b|\b(?:table|figure)s? (?:above|below)\b', body)
caps = '\n'.join(t for n, t in paras if n in ('Table Caption', 'Figure Caption', 'Table Note'))
res['colour_words_in_captions_notes'] = re.findall(r'(?i)\b(?:colou?r\w*|blue|red|green|orange|yellow|purple|black|gray|grey|shaded|dashed|dotted)\b', caps)
res['first_person_in_body'] = sorted(set(re.findall(r"(?i)\b(we|our|ours|us)\b", body)))
# layout
s = doc.sections[0]
res['layout'] = {'page_in': [round(Emu(s.page_width).inches, 2), round(Emu(s.page_height).inches, 2)], 'margins_in': [round(Emu(x).inches, 2) for x in (s.top_margin, s.bottom_margin, s.left_margin, s.right_margin)]}
st = doc.styles
def sty(n):
    x = st[n]; f = x.font; pf = x.paragraph_format
    return {'font': f.name, 'size': f.size.pt if f.size else None, 'bold': f.bold, 'italic': f.italic, 'line_spacing': pf.line_spacing, 'first_indent_in': round(Emu(pf.first_line_indent).inches, 2) if pf.first_line_indent is not None else None, 'align': str(pf.alignment)}
res['styles'] = {n: sty(n) for n in ['Normal', 'Heading 1', 'Heading 2', 'Heading 3', 'Title', 'Reference', 'Table Caption', 'Figure Caption', 'Table Text', 'Table Note', 'Equation']}
# figures
import xml.etree.ElementTree as ET
imgs = []
for dr in doc.element.body.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
    imgs.append([round(int(dr.get('cx')) / 914400, 3), round(int(dr.get('cy')) / 914400, 3)])
res['docx_images_inches'] = imgs
# equations
res['equations'] = {'display_paragraphs': sum(1 for n, t in paras if n == 'Equation'), 'omml_objects': sum(1 for _ in doc.element.body.iter(MN + 'oMath')), 'images_used_for_equations': False}
# hidden/unwanted
x = z.read('word/document.xml').decode()
res['hidden_artifacts'] = {tag: len(re.findall(tag, x)) for tag in ['<w:ins ', '<w:del ', '<w:commentRangeStart', '<w:vanish', '<w:fldSimple', '<w:footnoteReference', '<w:bookmarkStart']}
core = z.read('docProps/core.xml').decode()
res['metadata'] = {'creator_empty': '<dc:creator></dc:creator>' in core, 'lastModifiedBy_empty': '<cp:lastModifiedBy></cp:lastModifiedBy>' in core, 'parts': z.namelist()}
ident = [t[:90] for n, t in paras if re.search(r'naslouby|salahe|lachgar|hrimech|LAMSAD|L2IS|Hassan First|Cadi Ayyad', t, re.I)]
res['identifying_text_paragraphs'] = ident
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: res[k] for k in ['title', 'abstract', 'word_counts', 'key_terms', 'numbering', 'directional_phrases', 'colour_words_in_captions_notes', 'first_person_in_body', 'layout', 'hidden_artifacts', 'identifying_text_paragraphs']}, indent=1, ensure_ascii=False)[:5000])
