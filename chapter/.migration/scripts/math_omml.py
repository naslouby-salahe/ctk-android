#!/usr/bin/env python3
"""LaTeX math -> OMML (m:oMath) via pandoc; cached in staging/omml_cache.json (keyed by tex)."""
import json, os, re, subprocess, sys, tempfile, zipfile
from lxml import etree
M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
CACHE = f'{M}/staging/omml_cache.json'
PANDOC = f'{M}/.venv/lib/python3.12/site-packages/pypandoc/files/pandoc'
MN = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
WN = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def convert(texs):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    todo = [t for t in dict.fromkeys(texs) if t not in cache]
    if todo:
        md = '\n\n'.join('$' + t + '$' for t in todo) + '\n'
        with tempfile.TemporaryDirectory() as d:
            open(f'{d}/m.md', 'w').write(md)
            subprocess.run([PANDOC, f'{d}/m.md', '-f', 'markdown', '-t', 'docx', '-o', f'{d}/m.docx'], check=True)
            x = etree.fromstring(zipfile.ZipFile(f'{d}/m.docx').read('word/document.xml'))
        paras = x.findall(f'.//{{{WN}}}body/{{{WN}}}p')
        assert len(paras) == len(todo), (len(paras), len(todo))
        for t, p in zip(todo, paras):
            om = p.findall(f'.//{{{MN}}}oMath')
            assert len(om) == 1, (t, len(om))
            cache[t] = etree.tostring(om[0]).decode()
        json.dump(cache, open(CACHE, 'w'), indent=0, ensure_ascii=False)
    return {k: (fix_bar_delimiters(v) if '<m:t>|</m:t>' in v else v) for k, v in cache.items()}
def _is_bar(el):
    t = el.findall(f'{{{MN}}}t')
    return el.tag == f'{{{MN}}}r' and len(t) == 1 and (t[0].text or '') == '|' and len(el) <= 2

def fix_bar_delimiters(xml):
    """Campaign 2 repair: pandoc leaves a bare '|...|' (e.g. cardinality |T|) as two operator runs. Word keeps it, but
    LibreOffice parses '|' as an infix operator (red inverted question marks, swallowed punctuation). Wrap each sibling
    pair in a native <m:d> with begChr/endChr '|'. Content between the bars is moved unchanged."""
    root = etree.fromstring(xml)
    for parent in list(root.iter()):
        kids = list(parent)
        bars = [i for i, k in enumerate(kids) if _is_bar(k)]
        if len(bars) < 2 or len(bars) % 2: continue
        for a, b in reversed(list(zip(bars[::2], bars[1::2]))):
            d = etree.Element(f'{{{MN}}}d'); dpr = etree.SubElement(d, f'{{{MN}}}dPr')
            for tag in ('begChr', 'endChr'):
                c = etree.SubElement(dpr, f'{{{MN}}}{tag}'); c.set(f'{{{MN}}}val', '|')
            e = etree.SubElement(d, f'{{{MN}}}e')
            for k in kids[a + 1:b]: e.append(k)
            parent.insert(a, d)
            parent.remove(kids[a]); parent.remove(kids[b])
    return etree.tostring(root).decode()

if __name__ == '__main__':
    c = convert(sys.argv[1:])
    for t in sys.argv[1:]: print(t, '\n  ', re.sub(r'xmlns:\w+="[^"]*"', '', c[t])[:600])
