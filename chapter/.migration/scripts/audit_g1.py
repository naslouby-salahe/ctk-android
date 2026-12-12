#!/usr/bin/env python3
"""G1: independent structured comparison. LaTeX is parsed by *pandoc* (independent of ltx_ir.py); DOCX is read with python-docx/lxml.
usage: audit_g1.py CANDIDATE.docx OUT.json"""
import json, os, re, shutil, subprocess, sys, unicodedata
from collections import Counter
from lxml import etree
from docx import Document
import sys as _s; _s.path.insert(0, '/home/naslouby/Projects/ctk-android/chapter/.migration/scripts')
from mathtext import math_kind
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
PANDOC = f'{M}/.venv/lib/python3.12/site-packages/pypandoc/files/pandoc'
G = f'{M}/staging/g1'
shutil.rmtree(G, ignore_errors=True); os.makedirs(G)
shutil.copytree(f'{SRC}/sections', f'{G}/sections')
mt = open(f'{SRC}/main.tex').read()
body = mt[mt.index('\\end{center}') + len('\\end{center}'):mt.index('\\end{document}')]
body = body.replace('\\begin{spacing}{1.02}', '').replace('\\end{spacing}', '').replace('\\printbibliography[heading=bibliography]', '')
open(f'{G}/wrap.tex', 'w').write('\\documentclass{article}\n\\usepackage{amsmath,booktabs,tabularx,array,makecell,graphicx}\n\\newcommand{\\tablenote}[1]{\\par\\textit{Note.} #1\\par}\n\\begin{document}\n' + body + '\n\\end{document}\n')
r = subprocess.run([PANDOC, 'wrap.tex', '-f', 'latex', '-t', 'json'], cwd=G, capture_output=True, text=True)
open(f'{G}/pandoc.err', 'w').write(r.stderr)
ast = json.loads(r.stdout)
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def norm(t):
    t = unicodedata.normalize('NFKC', t).replace('\u2212', '-')
    return re.sub(r'\s+', ' ', t.replace('\u00a0', ' ').replace('\u2009', ' ').replace('\u2003', ' ')).strip()

caps = {'cites': []}
def inl(xs, math_sink=None):
    out = []
    for x in xs:
        t = x['t']
        if t == 'Str': out.append(x['c'])
        elif t in ('Space', 'SoftBreak', 'LineBreak'): out.append(' ')
        elif t in ('Emph', 'Strong', 'Underline', 'SmallCaps', 'Superscript', 'Subscript', 'Strikeout', 'Span'):
            c = x['c']; out.append(inl(c[-1] if t == 'Span' else c, math_sink))
        elif t == 'Quoted': q = x['c'][0]['t']; out.append(('\u201c', '\u201d') [0] + inl(x['c'][1], math_sink) + '\u201d' if q == 'DoubleQuote' else '\u2018' + inl(x['c'][1], math_sink) + '\u2019')
        elif t == 'Math':
            if math_sink is not None: math_sink.append(x['c'][1])
            kind_, v_ = math_kind(x['c'][1])
            out.append(v_ if kind_ == 'simple' else (''.join(('' if False else y[0]) for y in v_) if kind_ == 'text' else '\ufffcM'))
        elif t == 'Cite':
            caps['cites'].append([c['citationId'] for c in x['c'][0]]); out.append('\ufffcC')
        elif t == 'Link': out.append(inl(x['c'][1], math_sink))
        elif t == 'Code': out.append(x['c'][1])
        elif t == 'RawInline':
            f, s = x['c']
            if f == 'latex' and re.match(r'\\(cite|parencite|textcite)', s): out.append('\ufffcC')
            else: out.append('')
        elif t == 'Note': out.append('')
        else: out.append('')
    return ''.join(out)

blocks = []; maths = []; tables = []; figs = []
LAB = json.load(open(f'{M}/staging/ir.json'))['labels']
def blk(b, ctx=None):
    t = b['t']
    if t in ('Para', 'Plain'): blocks.append(('para', inl(b['c'], maths)))
    elif t == 'Header': blocks.append(('h%d' % b['c'][0], inl(b['c'][2], maths)))
    elif t == 'BulletList' or t == 'OrderedList' or t == 'DefinitionList':
        items = b['c'] if t == 'BulletList' else (b['c'][1] if t == 'OrderedList' else b['c'])
        for it in items:
            if t == 'DefinitionList':
                term, defs = it; lab = inl(term, maths); body_ = []
                for d in defs:
                    for bb in d: body_.append(bb)
                tmp = []; 
                save = len(blocks)
                for bb in body_: blk(bb)
                if len(blocks) > save: blocks[save] = ('li', lab + ' ' + blocks[save][1])
            else:
                save = len(blocks)
                for bb in it: blk(bb)
                for i in range(save, len(blocks)): blocks[i] = ('li', blocks[i][1])
    elif t == 'Div':
        for bb in b['c'][1]: blk(bb)
    elif t == 'Table':
        cap = b['c'][1]['caption'] if isinstance(b['c'][1], dict) else None
        # pandoc 3 table: [attr, caption, colspecs, head, bodies, foot]
        attr, caption, specs, head, bodies, foot = b['c']
        ctext = ''
        for cb in caption[1]:
            if cb['t'] in ('Plain', 'Para'): ctext += inl(cb['c'], maths)
        rows = []
        def rowlist(rs):
            for rw in rs:
                rows.append([(norm(' '.join(inl(bb['c'], maths) for bb in c[4] if bb['t'] in ('Plain', 'Para'))), c[2], c[3]) for c in rw[1]])
        rowlist(head[1])
        for bd in bodies: rowlist(bd[2]); rowlist(bd[3])
        rowlist(foot[1])
        tables.append({'caption': ctext, 'rows': rows}); blocks.append(('table', ctext))
    elif t == 'Figure':
        cap = b['c'][1]; ctext = ''
        for cb in cap[1]:
            if cb['t'] in ('Plain', 'Para'): ctext += inl(cb['c'], maths)
        figs.append(ctext); blocks.append(('figure', ctext))
        for bb in b['c'][2]: blk(bb)
    elif t in ('RawBlock', 'HorizontalRule'): pass
    else: pass
for b in ast['blocks']: blk(b)
json.dump({'blocks': blocks, 'tables': tables, 'figs': figs, 'cites': caps['cites'], 'maths': maths}, open(f'{G}/ast_summary.json', 'w'), indent=1, ensure_ascii=False)

# ---------------- DOCX side
doc = Document(sys.argv[1]); cr = json.load(open(f'{M}/staging/cites_rendered.json'))
cite_strs = sorted(set(cr['cites']), key=len, reverse=True)
body_el = doc.element.body
dblocks = []; dtables = []
def ptext(p):
    out = []
    for ch in p.iter():
        if ch.tag == W + 't': out.append(ch.text or '')
        elif ch.tag == W + 'tab': out.append('\t')
        elif ch.tag == W + 'br': out.append(' ')
        elif ch.tag == '{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath': out.append('\ufffcM'); 
    # drop text inside oMath
    s = []
    for r in p.iter(W + 'r'):
        # skip runs inside oMath
        a = r.getparent(); inmath = False
        while a is not None:
            if a.tag.endswith('}oMath'): inmath = True; break
            a = a.getparent()
        if inmath: continue
        for ch in r:
            if ch.tag == W + 't': s.append(ch.text or '')
            elif ch.tag == W + 'br': s.append(' ')
    return s
def para_text_with_math(p):
    parts = []
    for ch in p:
        if ch.tag == W + 'r':
            for c in ch:
                if c.tag == W + 't': parts.append(c.text or '')
                elif c.tag == W + 'br': parts.append(' ')
        elif ch.tag.endswith('}oMath'): parts.append('\ufffcM')
        elif ch.tag.endswith('}hyperlink'):
            for c in ch.iter(W + 't'): parts.append(c.text or '')
    return ''.join(parts)
styles = {s.style_id: s.name for s in doc.styles}
dmaths = 0
for el in body_el:
    if el.tag == W + 'p':
        sid = el.find(f'{W}pPr/{W}pStyle'); name = styles.get(sid.get(W + 'val')) if sid is not None else 'Normal'
        txt = para_text_with_math(el)
        dmaths += txt.count('\ufffcM')
        dblocks.append((name, txt))
    elif el.tag == W + 'tbl':
        rows = []
        for tr in el.findall(W + 'tr'):
            cells = []
            for tc in tr.findall(W + 'tc'):
                span = tc.find(f'{W}tcPr/{W}gridSpan'); sp = int(span.get(W + 'val')) if span is not None else 1
                cells.append((norm(' '.join(para_text_with_math(p) for p in tc.findall(W + 'p'))), sp))
            rows.append(cells)
        dtables.append(rows); dblocks.append(('TABLE', ''))
def strip_cites(t):
    for c in cite_strs: t = t.replace(c, '\ufffcC')
    return t
# normalise docx block list to compare with pandoc block list
seq_d = []
for name, txt in dblocks:
    if name in ('Title', 'Subtitle', 'Author Block', 'Author Affiliation', 'Header', 'Reference', 'Equation'): continue
    if name == 'TABLE': seq_d.append(('table', None)); continue
    t = strip_cites(txt)
    if name in ('Table Caption', 'Figure Caption'): t = re.sub(r'^(Table|Figure) \d+\.\s*', '', t); seq_d.append(('table' if name == 'Table Caption' else 'figure', t)); continue
    if name == 'Table Note': t = re.sub(r'^Note\.\s*', '', t); seq_d.append(('note', t)); continue
    if name == 'Figure': continue
    k = {'Heading 1': 'h1', 'Heading 2': 'h2', 'Heading 3': 'h3', 'List Item': 'li', 'List Number': 'li'}.get(name, 'para')
    seq_d.append((k, t))
# pandoc side: drop table cell blocks (not in blocks) ; notes are paras after table/figure -> mark
seq_p = []
for k, t in blocks:
    t = re.sub(r'\[((?:tab|fig|sec|eq):[^\]]*)\]', lambda m_: str(LAB[m_.group(1)][1]), norm(t))
    if k == 'para' and (t == '' or t.startswith('@')): continue
    seq_p.append((k, t))
# remove 'Note.' paras on pandoc side and convert to note kind
seq_p2 = []
for k, t in seq_p:
    if k == 'para' and t.startswith('Note.'): seq_p2.append(('note', re.sub(r'^Note\.\s*', '', t)))
    else: seq_p2.append((k, t))
def cmp_key(k, t): return (k, norm(t) if t is not None else None)
res = {'n_blocks_pandoc': len(seq_p2), 'n_blocks_docx': len(seq_d), 'mismatches': []}
import itertools, difflib
A = [cmp_key(*x) for x in seq_p2]; B = [cmp_key(*x) for x in seq_d]
# Table blocks: pandoc table caption text vs docx 'table' caption + 'TABLE' placeholder: pandoc emits ('table',caption) once; docx emits ('table',caption) then ('table',None)
B2 = []
for x in B:
    if x == ('table', None): continue
    B2.append(x)
# pandoc may emit the notes of tables inside table envs differently; compare as sequences of (kind,text) with text equality after stripping math/cite markers
def clean(t):
    if t is None: return None
    t = re.sub('[\ufffcMC]{0}', '', t)
    t = re.sub(r'(\ufffcM)[.,;:](?!\d)', r'\1', t)   # punctuation absorbed into the equation object (IGI math guide) is equal to punctuation after it
    return re.sub(r'\s+', ' ', t.replace('\ufffcM', '\u25a1').replace('\ufffcC', '\u25a0')).strip()
FL = ('table', 'figure', 'note')
fA = Counter((k, clean(t)) for k, t in A if k in FL and k != 'table'); fB = Counter((k, clean(t)) for k, t in B2 if k in FL and k != 'table')
A3 = [(k, clean(t)) for k, t in A if k not in FL]; B3 = [(k, clean(t)) for k, t in B2 if k not in FL]
sm = difflib.SequenceMatcher(None, A3, B3, autojunk=False)
ok = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': ok += i2 - i1; continue
    res['mismatches'].append({'op': tag, 'pandoc': A3[i1:i2], 'docx': B3[j1:j2]})
res['equal_blocks'] = ok
res['floats_multiset_diff'] = {'pandoc_only': [list(k) for k in (fA - fB)], 'docx_only': [list(k) for k in (fB - fA)], 'n_pandoc': sum(fA.values()), 'n_docx': sum(fB.values())}
# detail char diff for replaced pairs
det = []
for m in res['mismatches']:
    if m['op'] == 'replace' and len(m['pandoc']) == len(m['docx']):
        for a, b in zip(m['pandoc'], m['docx']):
            s2 = difflib.SequenceMatcher(None, a[1] or '', b[1] or '', autojunk=False)
            det.append([(t, (a[1] or '')[i1:i2], (b[1] or '')[j1:j2], (a[1] or '')[max(0, i1 - 20):i2 + 20]) for t, i1, i2, j1, j2 in s2.get_opcodes() if t != 'equal'])
res['replace_detail'] = det
# tables
res['tables'] = {'pandoc': len(tables), 'docx': len(dtables), 'detail': []}
for n, (pt, dt) in enumerate(zip(tables, dtables)):
    prow = [[norm(c[0]) for c in r] for r in pt['rows']]; drow = [[c[0] for c in r] for r in dt]
    pflat = [c.replace('\ufffcM', '') for r in prow for c in r if c]; dflat = [c for r in drow for c in r if c]
    res['tables']['detail'].append({'n': n + 1, 'pandoc_rows': len(prow), 'docx_rows': len(drow), 'pandoc_cells': len(pflat), 'docx_cells': len(dflat),
                                    'same_sequence': [norm(x) for x in pflat] == [norm(x).replace('\ufffcM', '') for x in dflat]})
res['math'] = {'pandoc_math_nodes': len(maths), 'docx_math_nodes_in_paragraphs': dmaths}
res['cites'] = {'pandoc_cite_nodes': len(caps['cites']), 'docx_expected': len(cr['cites'])}
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print('blocks pandoc/docx', len(seq_p2), len(seq_d), 'equal', ok, 'mismatch-groups', len(res['mismatches']), 'tables', res['tables']['pandoc'], res['tables']['docx'], 'math', res['math'], 'cites', res['cites'])
