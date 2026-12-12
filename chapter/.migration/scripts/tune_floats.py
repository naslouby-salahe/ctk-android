#!/usr/bin/env python3
"""Emulate LaTeX float placement: if a page ends with a large gap because the next page starts with a caption,
defer that float after one more paragraph. Iterates build -> Word render -> analyse (max 5 rounds). Writes staging/float_defer.json"""
import json, os, re, subprocess, sys
import pymupdf
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
DP = f'{M}/staging/float_defer.json'
GAP = 150  # points of blank space at page bottom considered a defect (~2.1 in)
def run(c): return subprocess.run(c, shell=True, cwd=M, capture_output=True, text=True)
defer = json.load(open(DP)) if os.path.exists(DP) else {}
for rnd in range(5):
    json.dump(defer, open(DP, 'w'), indent=1)
    r = run(f'.venv/bin/python scripts/build_docx.py staging/tune.raw.docx && .venv/bin/python scripts/finalize_docx.py staging/tune.raw.docx staging/tune.docx && bash scripts/word_render.sh staging/tune.docx rendered/tune.pdf')
    if r.returncode: print(r.stdout[-800:], r.stderr[-800:]); sys.exit(1)
    d = pymupdf.open(f'{M}/rendered/tune.pdf'); flags = []; gaps = []
    for i in range(len(d) - 1):
        pg = d[i]; bl = [b for b in pg.get_text('blocks') if b[1] > 60 and b[6] == 0]
        bottom = max((b[3] for b in bl), default=60)
        imgs = [im for im in pg.get_image_info()]; bottom = max([bottom] + [im['bbox'][3] for im in imgs])
        gap = 720 - bottom
        nxt = [b for b in d[i + 1].get_text('blocks') if b[1] > 60]
        first = (nxt[0][4] if nxt else '').strip()
        m = re.match(r'(Table|Figure) (\d+)\.', first)
        gaps.append((i + 1, round(gap)))
        if gap > GAP and m: flags.append((f'{m.group(1)} {m.group(2)}', i + 1, round(gap)))
    print(f'round {rnd}: pages={len(d)} flagged={flags}')
    if not flags: break
    for k, pg_, g in flags: defer[k] = defer.get(k, 0) + 1
json.dump(defer, open(DP, 'w'), indent=1); print('final defer', defer)
