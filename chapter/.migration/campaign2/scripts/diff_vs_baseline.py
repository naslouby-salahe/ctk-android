#!/usr/bin/env python3
"""Block-by-block text/structure diff of a candidate DOCX against the campaign-2 baseline; also compares paragraph style/format signatures, media hashes, tables.
usage: diff_vs_baseline.py CANDIDATE.docx OUT.md"""
import sys, json, zipfile, hashlib, subprocess, difflib, re
M='/home/naslouby/Projects/ctk-android/chapter/.migration'
cand, out = sys.argv[1], sys.argv[2]
subprocess.run([f'{M}/.venv/bin/python', f'{M}/campaign2/scripts/dump_paras.py', cand, '/tmp/claude-1000/cand_blocks.jsonl'], check=True, capture_output=True)
A=[json.loads(l) for l in open(f'{M}/campaign2/baseline/blocks.jsonl')]
B=[json.loads(l) for l in open('/tmp/claude-1000/cand_blocks.jsonl')]
def key(d): return (d['k'], d.get('style'), d.get('text') if d['k']=='p' else json.dumps(d.get('rows'),ensure_ascii=False))
res=[]; 
# strip structural OMML markers for comparing math content (delimiter structure changes allowed only for Eq.1)
def norm(t): return re.sub(r'<d>|<begChr:\|>|<endChr:\|>','',t) if isinstance(t,str) else t
sm=difflib.SequenceMatcher(None,[key(d) for d in A],[key(d) for d in B],autojunk=False)
n_eq=0
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': n_eq+=i2-i1; continue
    for a,b in zip(A[i1:i2],B[j1:j2]):
        res.append((op,a,b))
    for a in A[i1+(j2-j1):i2]: res.append(('delete',a,None))
    for b in B[j1+(i2-i1):j2]: res.append(('insert',None,b))
lines=[f'# Diff vs baseline (campaign 2)\ncandidate: {cand}\nblocks baseline {len(A)}, candidate {len(B)}, identical {n_eq}\n']
for op,a,b in res:
    lines.append(f'## {op} (baseline block {a["i"] if a else "-"} / candidate {b["i"] if b else "-"})')
    ta=(a or {}).get('text',''); tb=(b or {}).get('text','')
    if a and b and a['k']=='p' and b['k']=='p':
        s=difflib.SequenceMatcher(None,ta,tb,autojunk=False)
        for o,x1,x2,y1,y2 in s.get_opcodes():
            if o!='equal': lines.append(f'  {o}: {ta[max(0,x1-30):x2+30]!r} -> {tb[max(0,y1-30):y2+30]!r}')
        if a['style']!=b['style']: lines.append(f'  style {a["style"]} -> {b["style"]}')
    else: lines.append(f'  baseline={json.dumps(a,ensure_ascii=False)[:300]}\n  candidate={json.dumps(b,ensure_ascii=False)[:300]}')
za=zipfile.ZipFile(f'{M}/backups/CTK-Android_Chapter.pre_campaign2.docx'); zb=zipfile.ZipFile(cand)
ma={n:hashlib.sha256(za.read(n)).hexdigest() for n in za.namelist() if n.startswith('word/media/')}
mb={n:hashlib.sha256(zb.read(n)).hexdigest() for n in zb.namelist() if n.startswith('word/media/')}
lines.append(f'\nmedia identical: {ma==mb} ({len(ma)} files)')
open(out,'w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
