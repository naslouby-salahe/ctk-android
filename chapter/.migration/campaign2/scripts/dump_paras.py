#!/usr/bin/env python3
"""Structured dump of a DOCX body: one line per block (paragraph/table) with style, key props, linearized text incl. OMML."""
import sys, zipfile, re, json
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
ns={'w':W,'m':M}
def q(t,p='w'): return '{%s}%s'%(ns[p],t)
def omml_text(el):
    out=[]
    for n in el.iter():
        if n.tag==q('t','m'): out.append(n.text or '')
        elif n.tag==q('chr','m'): out.append('<chr:%s>'%n.get(q('val','m')))
        elif n.tag in (q('begChr','m'),q('endChr','m'),q('sepChr','m')): out.append('<%s:%s>'%(etree.QName(n).localname,n.get(q('val','m'))))
        elif n.tag==q('f','m'): out.append('<f>')
        elif n.tag==q('sSup','m'): out.append('<sup>')
        elif n.tag==q('sSub','m'): out.append('<sub>')
        elif n.tag==q('sSubSup','m'): out.append('<subsup>')
        elif n.tag==q('d','m'): out.append('<d>')
    return ''.join(out)
def ptext(p):
    parts=[]
    for ch in p.iter():
        if ch.tag==q('t'): parts.append(ch.text or '')
        elif ch.tag==q('tab'): parts.append('\t')
        elif ch.tag==q('br'): parts.append('\n')
        elif ch.tag==q('oMath','m') and not any(a.tag==q('oMath','m') for a in ch.iterancestors()):
            parts.append('{M:'+omml_text(ch)+'}')
    # fix: t inside oMath also appended by iter; strip by recomputing
    return ''.join(parts)
def ptext2(p):
    parts=[]
    def walk(n):
        for c in n:
            if c.tag==q('oMath','m'): parts.append('{M:'+omml_text(c)+'}')
            elif c.tag==q('oMathPara','m'):
                for m in c: 
                    if m.tag==q('oMath','m'): parts.append('{MD:'+omml_text(m)+'}')
            elif c.tag==q('t'): parts.append(c.text or '')
            elif c.tag==q('tab'): parts.append('\t')
            elif c.tag==q('br'): parts.append('⏎')
            elif c.tag==q('drawing'): parts.append('[IMG]')
            elif c.tag in (q('rPr'),q('pPr')): pass
            else: walk(c)
    walk(p); return ''.join(parts)
def main(path,out):
    z=zipfile.ZipFile(path); doc=etree.fromstring(z.read('word/document.xml'))
    body=doc.find(q('body')); lines=[]
    for i,b in enumerate(body):
        if b.tag==q('p'):
            ps=b.find('w:pPr/w:pStyle',ns); st=ps.get(q('val')) if ps is not None else ''
            lines.append(json.dumps({'i':i,'k':'p','style':st,'text':ptext2(b)},ensure_ascii=False))
        elif b.tag==q('tbl'):
            rows=[]
            for tr in b.findall('w:tr',ns):
                rows.append([' '.join(ptext2(p) for p in tc.findall('.//w:p',ns)) for tc in tr.findall('w:tc',ns)])
            lines.append(json.dumps({'i':i,'k':'tbl','rows':rows},ensure_ascii=False))
        else: lines.append(json.dumps({'i':i,'k':etree.QName(b).localname}))
    open(out,'w').write('\n'.join(lines)+'\n'); print(len(lines),'blocks ->',out)
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
