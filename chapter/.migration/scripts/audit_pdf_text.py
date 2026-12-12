#!/usr/bin/env python3
"""G2: compare visible text of the DOCX (Word-rendered PDF) with the finalized latex/main.pdf.
usage: audit_pdf_text.py DOCX_RENDERED.pdf OUT.json
Method: per-page text via PyMuPDF; header band (page number) cropped; figure-internal text (DejaVu fonts) dropped from main.pdf;
normalisation = NFKC, ligatures, remove whitespace and hyphens (line-break hyphenation), keep every other character.
(1) ordered character-stream diff  (2) token multiset diff."""
import json, re, sys, unicodedata, difflib
from collections import Counter
import pymupdf
A = '/home/naslouby/Projects/ctk-android/chapter/latex/main.pdf'
def extract(path, drop_fig_fonts):
    out = []
    d = pymupdf.open(path)
    for pg in d:
        h = pg.rect.height
        for b in pg.get_text('dict', clip=pymupdf.Rect(0, 55, pg.rect.width, h))['blocks']:
            for ln in b.get('lines', []):
                for s in ln['spans']:
                    if drop_fig_fonts and 'DejaVu' in s['font']: continue
                    out.append(s['text'])
                out.append('\n')
    return ''.join(out)
def norm(t):
    t = unicodedata.normalize('NFKC', t)
    t = t.replace('−', '-').replace('‐', '-').replace('‑', '-')
    t = re.sub(r'[\s   ]+', ' ', t)
    return t
def stream(t):
    t = norm(t)
    return re.sub(r'[\s\-]', '', t)
def tokens(t):
    t = norm(t).replace('-', ' ')
    return re.findall(r"[A-Za-z0-9À-ɏͰ-Ͽ.,;:%+()\[\]=<>±’'“”\"/&?!–—|{}^_*]+", t)
if __name__ == '__main__':
    ta = extract(A, True); tb = extract(sys.argv[1], False)
    sa, sb = stream(ta), stream(tb)
    sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != 'equal']
    diffs = []
    for tag, i1, i2, j1, j2 in ops:
        diffs.append({'op': tag, 'pdf': sa[max(0, i1 - 25):i2 + 25], 'pdf_only': sa[i1:i2], 'docx_only': sb[j1:j2], 'ctx_docx': sb[max(0, j1 - 25):j2 + 25]})
    ca, cb = Counter(tokens(ta)), Counter(tokens(tb))
    only_pdf = {k: v for k, v in (ca - cb).items()}; only_docx = {k: v for k, v in (cb - ca).items()}
    res = {'chars_pdf': len(sa), 'chars_docx': len(sb), 'ratio': sm.ratio(), 'n_diffs': len(diffs), 'diffs': diffs,
           'tokens_only_in_main_pdf': only_pdf, 'tokens_only_in_docx': only_docx, 'words_pdf': len(tokens(ta)), 'words_docx': len(tokens(tb))}
    json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
    print('chars', len(sa), len(sb), 'ratio %.5f' % sm.ratio(), 'diff-ops', len(diffs), '| tokens pdf-only', sum(only_pdf.values()), 'docx-only', sum(only_docx.values()))
