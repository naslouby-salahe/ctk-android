#!/usr/bin/env python3
"""Cross-check references.bib against references_pdf/reference-inventory.csv (read-only). Reports, never fixes."""
import csv, json, re, sys
from pybtex.database import parse_file
C = '/home/naslouby/Projects/ctk-android/chapter'
bib = parse_file(f'{C}/latex/references.bib')
inv = {r['candidate_key']: r for r in csv.DictReader(open(f'{C}/references_pdf/reference-inventory.csv', encoding='utf-8'))}
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
out = {'bib_entries': len(bib.entries), 'inventory_rows': len(inv), 'in_bib_not_inventory': [], 'findings': []}
for k, e in bib.entries.items():
    r = inv.get(k)
    if not r: out['in_bib_not_inventory'].append(k); continue
    f = e.fields; ents = []
    iy = re.search(r'\d{4}', r['year']).group(0) if re.search(r'\d{4}', r['year'] or '') else ''
    by = f.get('year') or f.get('date', '')[:4]
    if iy and by and iy != by: ents.append(f'year bib={by} inventory={iy}')
    bd, idoi = norm(f.get('doi')), norm(r['doi_or_authoritative_identifier'])
    if bd and idoi and bd not in idoi and idoi not in bd: ents.append(f'doi bib={f.get("doi")} inventory={r["doi_or_authoritative_identifier"]}')
    bs = [norm(' '.join(p.last_names)) for p in e.persons.get('author', [])]
    ins = [norm(a.split()[-1]) for a in r['authors_in_byline_order'].split(';')]
    if bs and ins and bs[:3] != ins[:3] and not (len(bs) and bs[0] in ('', )) : ents.append(f'first authors bib={bs[:3]} inventory={ins[:3]}')
    bt, it = norm(re.sub(r'[{}]', '', f.get('title', ''))), norm(r['full_title'])
    if bt and it and bt[:40] != it[:40]: ents.append(f'title differs: bib={f.get("title","")[:70]!r} inventory={r["full_title"][:70]!r}')
    if ents: out['findings'].append({'key': k, 'diffs': ents})
out['in_inventory_not_bib'] = sorted(set(inv) - set(bib.entries))
json.dump(out, open(sys.argv[1], 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in out.items()}), )
for f in out['findings']: print(f)
