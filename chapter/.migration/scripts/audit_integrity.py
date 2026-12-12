#!/usr/bin/env python3
"""J: package-level integrity of the DOCX. usage: audit_integrity.py DOCX OUT.json"""
import hashlib, json, posixpath, re, sys, zipfile
from lxml import etree
p = sys.argv[1]; z = zipfile.ZipFile(p); names = set(z.namelist()); res = {'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest(), 'problems': []}
res['zip_test'] = z.testzip()
for n in names:
    if n.endswith('.xml') or n.endswith('.rels'):
        try: etree.fromstring(z.read(n))
        except Exception as e: res['problems'].append(f'XML parse error {n}: {e}')
ct = etree.fromstring(z.read('[Content_Types].xml')); NS = {'c': 'http://schemas.openxmlformats.org/package/2006/content-types'}
defaults = {d.get('Extension').lower() for d in ct.findall('c:Default', NS)}; overrides = {o.get('PartName') for o in ct.findall('c:Override', NS)}
for n in names:
    if n == '[Content_Types].xml': continue
    if '/' + n not in overrides and n.rsplit('.', 1)[-1].lower() not in defaults: res['problems'].append(f'no content type for {n}')
for o in overrides:
    if o.lstrip('/') not in names: res['problems'].append(f'override for missing part {o}')
rid_all = {}
for n in sorted(names):
    if n.endswith('.rels'):
        base = posixpath.dirname(posixpath.dirname(n))
        for r in etree.fromstring(z.read(n)):
            rid_all[(n, r.get('Id'))] = r.get('Target')
            if r.get('TargetMode') == 'External': res['problems'].append(f'external relationship in {n}: {r.get("Target")}'); continue
            tgt = posixpath.normpath(posixpath.join(base, r.get('Target'))) if not r.get('Target').startswith('/') else r.get('Target').lstrip('/')
            if tgt not in names: res['problems'].append(f'broken relationship {n} {r.get("Id")} -> {tgt}')
doc = z.read('word/document.xml').decode()
used = set(re.findall(r'r:(?:embed|id|link)="([^"]+)"', doc))
have = {i for (n, i) in rid_all if n == 'word/_rels/document.xml.rels'}
if used - have: res['problems'].append(f'unresolved r:id in document: {used - have}')
unused_media = [n for n in names if n.startswith('word/media/')]
res['media'] = {n: hashlib.sha256(z.read(n)).hexdigest()[:12] for n in sorted(unused_media)}
if len(set(res['media'].values())) != len(res['media']): res['problems'].append('duplicate media files')
ids = re.findall(r'<wp:docPr id="(\d+)"', doc)
if len(ids) != len(set(ids)): res['problems'].append('duplicate docPr ids')
res['external_hyperlinks'] = len(re.findall(r'TargetMode="External"', ''.join(z.read(n).decode() for n in names if n.endswith('.rels'))))
tmp = [m for m in re.findall(r'(?:/tmp/|/home/|C:\\\\|\\\\wsl|file://)[^<"\s]*', ''.join(z.read(n).decode(errors='ignore') for n in names if n.endswith('.xml') or n.endswith('.rels')))]
res['temp_paths_found'] = tmp[:5]
# duplicate consecutive paragraphs
paras = re.findall(r'<w:p[ >].*?</w:p>', doc, flags=re.S)
txts = [''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', q)) for q in paras]
res['paragraphs'] = len(paras)
res['adjacent_duplicate_paragraphs'] = [t[:60] for a, t in zip(txts, txts[1:]) if a == t and len(t) > 30]
big = [t for t in txts if len(t) > 120]; from collections import Counter
res['duplicate_long_paragraphs'] = [t[:60] for t, c in Counter(big).items() if c > 1]
res['settings_attachedTemplate'] = 'attachedTemplate' in z.read('word/settings.xml').decode()
json.dump(res, open(sys.argv[2], 'w'), indent=1)
print('problems:', res['problems'], '| dup paragraphs:', res['adjacent_duplicate_paragraphs'], res['duplicate_long_paragraphs'], '| ext links', res['external_hyperlinks'], '| temp paths', res['temp_paths_found'])
