#!/usr/bin/env python3
"""G3 (numbers), G4 (inventory), reference/citation audit. usage: audit_g3g4_refs.py CANDIDATE.docx OUT.json"""
import json, re, sys, unicodedata, zipfile
from collections import Counter
from docx import Document
from lxml import etree
from pybtex.database import parse_file
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
MN = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
docx_path = sys.argv[1]
doc = Document(docx_path)
styles = {s.style_id: s.name for s in doc.styles}
ir = json.load(open(f'{M}/staging/ir.json')); cr = json.load(open(f'{M}/staging/cites_rendered.json'))
out = {}
# ---------- DOCX text, split by role
roles = []  # (style, text)
def ptxt(p, math=True):
    s = []
    for ch in p:
        if ch.tag == W + 'r':
            for c in ch:
                if c.tag == W + 't': s.append(c.text or '')
                elif c.tag == W + 'tab': s.append('\t')
        elif ch.tag == MN + 'oMath' and math: s.append(''.join(t.text or '' for t in ch.iter(MN + 't')))
    return ''.join(s)
tables_n = 0
for el in doc.element.body:
    if el.tag == W + 'p':
        sid = el.find(f'{W}pPr/{W}pStyle'); nm = styles.get(sid.get(W + 'val')) if sid is not None else 'Normal'
        roles.append((nm, ptxt(el)))
    elif el.tag == W + 'tbl':
        tables_n += 1
        for p in el.iter(W + 'p'): roles.append(('TABLECELL', ptxt(p)))
# ---------- G3 numbers
NUM = re.compile(r'(?<![\w.])[+\-]?(?:\d[\d,]*\.?\d*|\.\d+)%?')
def nums(t):
    t = unicodedata.normalize('NFKC', t).replace('\u2212', '-').replace('\u2013', '-').replace('\u00a0', ' ')
    t = re.sub(r'\b(Tables?|Figures?|Sections?|Equations?)\s+\d+(\.\d+)?(\s*-\s*\d+)?', r'\1', t)
    return [x.rstrip('.,') for x in NUM.findall(t)]
src = ''; mt = open(f'{SRC}/main.tex').read()
for f in ['abstract', 'introduction', 'related-work', 'ctk-framework', 'experimental-design', 'evaluation-protocol', 'results', 'discussion', 'threats-to-validity', 'future-research', 'conclusion', 'key-terms']:
    src += re.sub(r'(?<!\\)%.*', '', open(f'{SRC}/sections/{f}.tex').read()) + '\n'
s2 = src
for pat in [r'\\label\{[^}]*\}', r'\\(?:parencite|textcite)(?:\[[^\]]*\])*\{[^}]*\}', r'\\ref\{[^}]*\}', r'\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}', r'\\begin\{(?:tabularx|minipage)\}(?:\{[^}]*\})+',
            r'\\begin\{tabular\}\{[^}]*\}', r'\\multicolumn\{\d+\}\{[^}]*\}', r'\\cmidrule(?:\([^)]*\))?\{[^}]*\}', r'\\href\{[^}]*\}', r'\\url\{[^}]*\}', r'\\begin\{(?:table|figure)\}\[[^\]]*\]', r'\\item\[', r'\\large|\\small|\\footnotesize']:
    s2 = re.sub(pat, ' ', s2)
s2 = re.sub(r'\\(?:begin|end)\{align\}.*?\\end\{align\}', ' EQ ', s2, flags=re.S) if False else s2
s2 = s2.replace('\\%', '%').replace('~', ' ').replace('\\;', ' ').replace('--', '-')
src_nums = Counter(nums(s2))
d_body = '\n'.join(t for n, t in roles if n not in ('Reference', 'Header', 'Title', 'Subtitle', 'Author Block', 'Author Affiliation'))
d_body = re.sub(r'^(Table|Figure) \d+\.', r'\1', d_body, flags=re.M)
d_body = re.sub(r'\t\(\d\)$', '', d_body, flags=re.M)
for c in sorted(set(cr['cites']), key=len, reverse=True): d_body = d_body.replace(c, ' ')
doc_nums = Counter(nums(d_body))
only_src = src_nums - doc_nums; only_doc = doc_nums - src_nums
out['g3_numbers'] = {'src_numeric_tokens': sum(src_nums.values()), 'docx_numeric_tokens': sum(doc_nums.values()), 'only_in_latex_source': dict(only_src), 'only_in_docx': dict(only_doc)}
# ---------- G4 inventory
def cnt(style): return sum(1 for n, _ in roles if n == style)
raw = {f: open(f'{SRC}/sections/{f}.tex').read() for f in ['abstract', 'introduction', 'related-work', 'ctk-framework', 'experimental-design', 'evaluation-protocol', 'results', 'discussion', 'threats-to-validity', 'future-research', 'conclusion', 'key-terms']}
allraw = ''.join(raw.values()) + mt
inv = {
 'latex_sections_numbered': len(re.findall(r'\\section\{', allraw)), 'latex_sections_starred': len(re.findall(r'\\section\*\{', allraw)),
 'latex_subsections': len(re.findall(r'\\subsection\{', allraw)), 'latex_figures': len(re.findall(r'\\begin\{figure\}', allraw)), 'latex_tables': len(re.findall(r'\\begin\{table\}', allraw)),
 'latex_equation_lines': 1 + len(re.findall(r'\\label\{eq:(?:ctk|pooling|total)\}', allraw)), 'latex_footnotes': len(re.findall(r'\\footnote\\{', allraw)),
 'latex_parencite+textcite': len(re.findall(r'\\(?:parencite|textcite)', allraw)), 'latex_bib_entries': len(parse_file(f'{SRC}/references.bib').entries),
 'latex_list_items': len(re.findall(r'\\item', allraw)), 'latex_keyterms': len(re.findall(r'\\noindent\\textbf\{', raw['key-terms'])),
 'docx_heading1': cnt('Heading 1'), 'docx_heading2': cnt('Heading 2'), 'docx_heading3': cnt('Heading 3'), 'docx_tables': tables_n, 'docx_figure_captions': cnt('Figure Caption'), 'docx_table_captions': cnt('Table Caption'),
 'docx_equation_paragraphs': cnt('Equation'), 'docx_images': len([n for n in zipfile.ZipFile(docx_path).namelist() if n.startswith('word/media/')]), 'docx_references': cnt('Reference'),
 'docx_list_items': cnt('List Item') + cnt('List Number'), 'docx_footnotes_part': 'word/footnotes.xml' in zipfile.ZipFile(docx_path).namelist(),
}
kt_i = [i for i, (n, t) in enumerate(roles) if n == 'Heading 1' and t == 'Key Terms and Definitions'][0]
inv['docx_keyterms'] = sum(1 for n, t in roles[kt_i + 1:] if n == 'Body Text No Indent')
inv['docx_omml_inline_and_display'] = sum(1 for _ in doc.element.body.iter(MN + 'oMath'))
inv['ir_omml_expected'] = None
out['g4_inventory'] = inv
# ---------- citations in order
alltxt = [t for n, t in roles if n not in ('Reference', 'Header')]
joined = '\n'.join(alltxt)
exp = Counter(cr['cites']); miss = []
for c, k in exp.items():
    got = joined.count(c)
    if got != k: miss.append((c, k, got))
out['citations'] = {'expected': len(cr['cites']), 'found_in_order': sum(exp.values()) - sum(max(0, k - joined.count(c)) for c, k in exp.items()), 'missing': miss}
# raw leftovers
bad = [t[:80] for n, t in roles if re.search(r'\\[a-zA-Z]+\{|\\(?:texttt|textbf|emph|cite|ref)\b|\[\?\]|@@|TODO|FIXME|\?\?', t)]
out['raw_latex_or_placeholder_paragraphs'] = bad
# ---------- references vs bib metadata
bib = parse_file(f'{SRC}/references.bib')
def clean(t):
    t = re.sub(r'[{}\\]', '', t); t = unicodedata.normalize('NFKC', t).lower().replace('\u2019', "'").replace('\u2013', '-').replace('--', '-')
    return re.sub(r'\s+', ' ', t).strip()
refs = [t for n, t in roles if n == 'Reference']
res = []
for key, e in bib.entries.items():
    f = {k.lower(): v for k, v in e.fields.items()}
    authors = e.persons.get('author', [])
    sur = [clean(' '.join(a.prelast_names + a.last_names)) for a in authors]
    # locate reference by first-author surname+year+title head
    cand = None
    title = clean(f['title']); tw = title.split()[:5]
    for r in refs:
        rc = clean(r)
        if all(w in rc for w in tw): cand = r; break
    row = {'key': key, 'found': cand is not None, 'checks': {}}
    if cand:
        rc = clean(cand)
        pos = 0; ok_auth = True
        for s_ in sur:
            k = rc.find(s_, pos)
            if k < 0: ok_auth = False; break
            pos = k + len(s_)
        row['checks']['authors_in_order'] = ok_auth and len(sur) >= 1
        row['checks']['year'] = f['date'][:4] in cand
        row['checks']['title'] = title.replace('  ', ' ') in rc
        for fld in ('journaltitle', 'booktitle'):
            if fld in f: row['checks'][fld] = clean(f[fld]) in rc
        for fld in ('volume', 'number'):
            if fld in f: row['checks'][fld] = f[fld] in cand
        if 'pages' in f: row['checks']['pages'] = f['pages'].replace('--', '\u2013') in cand
        if 'eid' in f: row['checks']['eid'] = f['eid'] in cand
        if 'doi' in f: row['checks']['doi'] = ('https://doi.org/' + f['doi']) in cand
        if 'url' in f: row['checks']['url'] = f['url'] in cand
        row['checks']['no_et_al'] = 'et al' not in cand
    res.append(row)
out['reference_audit'] = {'bib_entries': len(bib.entries), 'docx_references': len(refs), 'entries': res,
                          'failed_checks': [(r['key'], k) for r in res for k, v in r['checks'].items() if not v] + [(r['key'], 'NOT FOUND') for r in res if not r['found']]}
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False, default=str)
print('G3 only-src', sum(only_src.values()), 'only-docx', sum(only_doc.values()))
print('G4', json.dumps(inv))
print('cites', out['citations']['found_in_order'], '/', out['citations']['expected'], 'raw', bad[:3])
print('refs failed checks', out['reference_audit']['failed_checks'])
