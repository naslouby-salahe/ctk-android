#!/usr/bin/env python3
"""Render every citation occurrence + the bibliography with the manuscript's own biblatex-apa engine
(isolated copy in staging/cites_build). Produces staging/cites_rendered.json:
  {'cites':[text,...] (document order), 'refs':[{'key':..,'runs':[{'text','i'}]},...]}"""
import json, os, re, shutil, subprocess, sys
import pymupdf
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
B = f'{M}/staging/cites_build'
ir = json.load(open(f'{M}/staging/ir.json'))
sys.path.insert(0, f'{M}/scripts')
from ltx_ir import iter_cites
cites = list(iter_cites(ir))
assert all(c['cid'] == n for n, c in enumerate(cites))
os.makedirs(B, exist_ok=True)
for f in ('preamble.tex', 'references.bib'): shutil.copy(f'{SRC}/{f}', B)
lines = []
for n, c in enumerate(cites):
    cmd = '\\parencite' if c['kind'] == 'paren' else '\\textcite'
    post = '[' + c['post'].replace('\u00a0', '~').replace('\u2013', '--') + ']' if c['post'] else ''
    lines.append(f"@@{n}@@ {cmd}{post}{{{','.join(c['keys'])}}} @@/{n}@@\\par")
tex = '\\documentclass[11pt,letterpaper]{article}\n\\input{preamble}\n\\geometry{paperwidth=150in,paperheight=60in,margin=1in}\n\\addbibresource{references.bib}\n\\begin{document}\n\\nocite{*}\n' + '\n'.join(lines) + '\n\\newpage\\printbibliography[heading=bibliography]\n\\end{document}\n'
open(f'{B}/cites.tex', 'w').write(tex)
r = subprocess.run(['latexmk', '-pdf', '-interaction=nonstopmode', 'cites.tex'], cwd=B, capture_output=True, text=True)
if not os.path.exists(f'{B}/cites.pdf'): print(r.stdout[-2000:]); sys.exit('build failed')
doc = pymupdf.open(f'{B}/cites.pdf')
full = ''
refs_lines = []
in_refs = False
for pno, page in enumerate(doc):
    d = page.get_text('dict')
    txt = page.get_text()
    if 'References' in txt.split('\n')[0:3] or in_refs:
        pass
    full += txt + '\n'
# in-text cites
flat = re.sub(r'\s+', ' ', full)
out_c = []
for n in range(len(cites)):
    m = re.search(rf'@@{n}@@ (.*?) @@/{n}@@', flat)
    out_c.append(m.group(1).replace('- ', '-') if m else None)
# references: pages after the last cite page
ref_start = None
for pno, page in enumerate(doc):
    if re.search(r'^References\s*$', page.get_text(), re.M): ref_start = pno
entries = []
for pno in range(ref_start, len(doc)):
    d = doc[pno].get_text('dict')
    for blk in d['blocks']:
        for ln in blk.get('lines', []):
            spans = [s for s in ln['spans'] if s['text'].strip() or s['text']]
            if not spans: continue
            x0 = ln['bbox'][0]; y0 = ln['bbox'][1]
            text = ''.join(s['text'] for s in spans)
            if text.strip() in ('References',) or (y0 < 60 and re.fullmatch(r'\s*\d+\s*', text)): continue
            entries.append((x0, ln, spans))
left = min(e[0] for e in entries)
refs = []
for x0, ln, spans in entries:
    new = x0 < left + 5
    if new: refs.append([])
    refs[-1].append(spans)
out_r = []
for ent in refs:
    runs = []
    for spans in ent:
        for s in spans:
            it = bool(s['flags'] & 2) or 'Italic' in s['font'] or 'Ital' in s['font']
            t = s['text']
            if runs and runs[-1]['i'] == it: runs[-1]['text'] += t
            else: runs.append({'text': t, 'i': it})
        runs[-1]['text'] += ' '
    # merge same-style neighbours, fix hyphenation at line breaks (keep as is: lines end with space)
    # move boundary whitespace out of italic runs
    fixed = []
    for r_ in runs:
        t = r_['text']
        if r_['i']:
            lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
            if lead: fixed.append({'text': lead, 'i': False})
            fixed.append({'text': t.strip(), 'i': True})
            if trail: fixed.append({'text': trail, 'i': False})
        else: fixed.append(r_)
    runs = [r_ for r_ in fixed if r_['text']]
    merged = []
    for r_ in runs:
        if merged and merged[-1]['i'] == r_['i']: merged[-1]['text'] += r_['text']
        else: merged.append(dict(r_))
    for r_ in merged: r_['text'] = re.sub(r'\s+', ' ', r_['text'])
    merged[0]['text'] = merged[0]['text'].lstrip(); merged[-1]['text'] = merged[-1]['text'].rstrip()
    out_r.append({'runs': merged})
json.dump({'cites': out_c, 'refs': out_r, 'n_cites': len(cites)}, open(f'{M}/staging/cites_rendered.json', 'w'), indent=1, ensure_ascii=False)
print('cites', len(out_c), 'missing', sum(c is None for c in out_c), 'refs', len(out_r))
