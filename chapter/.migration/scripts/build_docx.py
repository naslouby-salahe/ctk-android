#!/usr/bin/env python3
"""IR -> DOCX (IGI Global book-chapter manuscript, APA 7 defaults). Deterministic; writes to a staging path.
usage: build_docx.py OUT.docx
"""
import copy, json, os, re, sys, hashlib
from lxml import etree
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsdecls
from docx.shared import Pt, Inches, RGBColor, Emu
import pymupdf

M = '/home/naslouby/Projects/ctk-android/chapter/.migration'
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
sys.path.insert(0, f'{M}/scripts')
import math_omml

FONT = 'Times New Roman'
MN = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
TEXT_W = 6.5  # inches

ir = json.load(open(f'{M}/staging/ir.json'))
cr = json.load(open(f'{M}/staging/cites_rendered.json'))
LABELS = ir['labels']
SIMPLE = re.compile(r'^[\s\d.,+\-\[\]()<>=|%]*$')

# ------------------------------------------------------------------ math preparation
from mathtext import GREEK_T, simple_math_runs, math_kind


def absorb_math_punct(runs):
    """IGI math guide: punctuation directly after an inline equation object belongs inside the object.
    Only for runs rendered as native OMML; moves the character, the visible text is unchanged."""
    out = [dict(r) for r in runs]
    for i in range(len(out) - 1):
        a, b = out[i], out[i + 1]
        if a['k'] == 'math' and b['k'] == 't' and math_kind(a['tex'])[0] == 'omml' and b['text'][:1] in '.,;:' and not re.match(r'[.,;:]\d', b['text'][:2]):
            a['tex'] = a['tex'] + b['text'][0]; b['text'] = b['text'][1:]
    return [r for r in out if not (r['k'] == 't' and r['text'] == '')]

def collect_math():
    out = []
    def walk(runs):
        for r in absorb_math_punct(runs or []):
            if r['k'] == 'math' and math_kind(r['tex'])[0] == 'omml': out.append(r['tex'])
    for b in ir['blocks']:
        t = b['type']
        if t in ('para', 'heading'): walk(b['runs'])
        elif t == 'list':
            for it in b['items']: walk(it['runs']); walk(it['label'])
        elif t in ('table', 'figure'):
            walk(b['caption']); walk(b.get('note'))
            if t == 'table':
                for row in b['table']['rows']:
                    for c in row['cells']: walk(c['runs'])
        elif t == 'equation':
            for l in b['lines']: out.append(l['tex'])
    return out
OMML = math_omml.convert(collect_math())

# ------------------------------------------------------------------ document / styles
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
sec.header_distance = Inches(0.5); sec.footer_distance = Inches(0.5)

def set_fonts(rpr, name=FONT):
    for e in rpr.findall(qn('w:rFonts')): rpr.remove(e)
    rf = OxmlElement('w:rFonts')
    for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'): rf.set(qn('w:' + a), name)
    rpr.insert(0, rf)

def reset_style(st, size=12, bold=False, italic=False, font=FONT, color=None):
    el = st.element
    for e in el.findall(qn('w:rPr')): el.remove(e)
    rpr = OxmlElement('w:rPr'); el.append(rpr)
    set_fonts(rpr, font)
    if bold: rpr.append(OxmlElement('w:b')); rpr.append(OxmlElement('w:bCs'))
    if italic: rpr.append(OxmlElement('w:i')); rpr.append(OxmlElement('w:iCs'))
    c = OxmlElement('w:color'); c.set(qn('w:val'), '000000'); rpr.append(c)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(size * 2))); rpr.append(sz)
    szc = OxmlElement('w:szCs'); szc.set(qn('w:val'), str(int(size * 2))); rpr.append(szc)

def para_fmt(st, align=WD_ALIGN_PARAGRAPH.LEFT, first=0.0, left=0.0, before=0, after=0, line=2.0, keep_next=False,
             keep_lines=False, widow=True, page_break_before=False):
    pf = st.paragraph_format
    pf.alignment = align; pf.first_line_indent = Inches(first); pf.left_indent = Inches(left)
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE; pf.line_spacing = line
    pf.keep_with_next = keep_next; pf.keep_together = keep_lines; pf.widow_control = widow
    pf.page_break_before = page_break_before

styles = doc.styles
# docDefaults fonts
dd = styles.element.find(qn('w:docDefaults'))
if dd is not None:
    rpr = dd.find(qn('w:rPrDefault') + '/' + qn('w:rPr'))
    if rpr is not None:
        set_fonts(rpr)
        for e in rpr.findall(qn('w:lang')): rpr.remove(e)
        lg = OxmlElement('w:lang'); lg.set(qn('w:val'), 'en-US'); lg.set(qn('w:eastAsia'), 'en-US'); lg.set(qn('w:bidi'), 'ar-SA'); rpr.append(lg)
        for e in rpr.findall(qn('w:sz')) + rpr.findall(qn('w:szCs')): rpr.remove(e)
        for tag in ('sz', 'szCs'):
            e = OxmlElement('w:' + tag); e.set(qn('w:val'), '24'); rpr.append(e)
        lg_ = rpr.find(qn('w:lang')); rpr.remove(lg_); rpr.append(lg_)
    ppr = dd.find(qn('w:pPrDefault'))
    if ppr is not None: dd.remove(ppr)

normal = styles['Normal']; reset_style(normal, 12); para_fmt(normal, first=0.5, line=2.0)
def mk(name, base='Normal', **kw):
    try: st = styles[name]
    except KeyError: st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = styles[base] if base else None
    return st
body0 = mk('Body Text No Indent'); reset_style(body0, 12); para_fmt(body0, first=0, line=2.0)
body0.quick_style = True
title = styles['Title']; reset_style(title, 12, bold=True); para_fmt(title, WD_ALIGN_PARAGRAPH.CENTER, first=0, line=2.0, keep_next=True)
for e in title.element.xpath('./w:pPr/w:pBdr'): e.getparent().remove(e)
subtitle = styles['Subtitle']; reset_style(subtitle, 12, bold=True); para_fmt(subtitle, WD_ALIGN_PARAGRAPH.CENTER, first=0, line=2.0, keep_next=True)
author = mk('Author Block'); reset_style(author, 12); para_fmt(author, WD_ALIGN_PARAGRAPH.CENTER, first=0, line=1.0, after=0)
author_aff = mk('Author Affiliation'); reset_style(author_aff, 11); para_fmt(author_aff, WD_ALIGN_PARAGRAPH.CENTER, first=0, line=1.0, after=0)
H = {1: styles['Heading 1'], 2: styles['Heading 2'], 3: styles['Heading 3']}
reset_style(H[1], 12, bold=True); para_fmt(H[1], WD_ALIGN_PARAGRAPH.CENTER, first=0, line=2.0, keep_next=True, keep_lines=True)
reset_style(H[2], 12, bold=True); para_fmt(H[2], WD_ALIGN_PARAGRAPH.LEFT, first=0, line=2.0, keep_next=True, keep_lines=True)
reset_style(H[3], 12, bold=True, italic=True); para_fmt(H[3], WD_ALIGN_PARAGRAPH.LEFT, first=0, line=2.0, keep_next=True, keep_lines=True)
abstract = mk('Abstract Text', 'Body Text No Indent'); reset_style(abstract, 12); para_fmt(abstract, first=0, line=2.0)
# Campaign 2: APA 7 line-spacing page: table/figure number, title and notes are double-spaced, same 12-pt font as body.
cap_tab = mk('Table Caption'); reset_style(cap_tab, 12); para_fmt(cap_tab, first=0, line=2.0, before=0, after=0, keep_next=True, keep_lines=True)
cap_fig = mk('Figure Caption'); reset_style(cap_fig, 12); para_fmt(cap_fig, first=0, line=2.0, before=0, after=0, keep_next=True, keep_lines=True)
fig_p = mk('Figure'); reset_style(fig_p, 12); para_fmt(fig_p, WD_ALIGN_PARAGRAPH.CENTER, first=0, line=1.0, after=4, keep_next=True)
note = mk('Table Note'); reset_style(note, 12); para_fmt(note, first=0, line=2.0, before=6, after=0, keep_lines=True)
tcell = mk('Table Text'); reset_style(tcell, 10); para_fmt(tcell, first=0, line=1.0, before=1, after=1)
eq = mk('Equation'); reset_style(eq, 12); para_fmt(eq, WD_ALIGN_PARAGRAPH.LEFT, first=0, line=1.0, before=8, after=10, keep_lines=True)
eq.paragraph_format.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CENTER)
eq.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
ref = mk('Reference'); reset_style(ref, 12); para_fmt(ref, first=-0.5, left=0.5, line=2.0)
lst = mk('List Item'); reset_style(lst, 12); para_fmt(lst, first=0, left=0.5, line=2.0)
lstn = styles['List Number']; reset_style(lstn, 12); para_fmt(lstn, first=-0.25, left=0.75, line=2.0)
hdr = styles['Header']; reset_style(hdr, 12); para_fmt(hdr, WD_ALIGN_PARAGRAPH.RIGHT, first=0, line=1.0)
for e in hdr.element.xpath('./w:pPr/w:tabs'): e.getparent().remove(e)
# neutralise leftover template numbering indent on List Number
for e in lstn.element.xpath('./w:pPr/w:ind'): e.getparent().remove(e)
ind = OxmlElement('w:ind'); ind.set(qn('w:left'), '720'); ind.set(qn('w:hanging'), '360'); lstn.element.find(qn('w:pPr')).append(ind)

# ------------------------------------------------------------------ inline rendering
def add_text(p, text, b=False, i=False, sup=False, sub=False, mono=False, size=None):
    r = p.add_run(text)
    if b: r.bold = True
    if i: r.italic = True
    if sup: r.font.superscript = True
    if sub: r.font.subscript = True
    if mono:
        rpr = r._r.get_or_add_rPr(); set_fonts(rpr, 'Courier New')
    if size: r.font.size = Pt(size)
    return r

def add_omml(p, tex, display=False):
    el = etree.fromstring(OMML[tex])
    if display:
        for np_ in el.iter('{%s}naryPr' % MN):
            for e in np_.findall('{%s}limLoc' % MN): np_.remove(e)
            ll = etree.SubElement(np_, '{%s}limLoc' % MN); ll.set('{%s}val' % MN, 'undOvr')
            chr_ = np_.find('{%s}chr' % MN)
            if chr_ is not None: chr_.addnext(ll)
    p._p.append(el)

HEAD_TITLE = {b['label']: ''.join(r.get('text', '') for r in b['runs']) for b in ir['blocks'] if b['type'] == 'heading' and b.get('label')}
def resolve_section_refs(runs):
    """Campaign 2: headings are unnumbered in the Word file, so 'Section 6' becomes the heading title ('Experimental Results')."""
    out = [dict(r) for r in runs]
    for i, r in enumerate(out):
        if r['k'] == 'ref' and LABELS[r['label']][0] == 'Section':
            prev = out[i - 1]
            assert prev['k'] == 't' and re.search(r'Section[\s\u00a0]$', prev['text']), prev
            prev['text'] = re.sub(r'Section[\s\u00a0]$', '', prev['text'])
            out[i] = {'k': 't', 'text': HEAD_TITLE[r['label']]}
    return out

def render_runs(p, runs, base=None, size=None):
    base = base or {}
    runs = resolve_section_refs(absorb_math_punct(runs))
    for r in runs:
        k = r['k']
        if k == 't':
            add_text(p, r['text'], b=r.get('b') or base.get('b'), i=r.get('i') or base.get('i'), sup=r.get('sup'), sub=r.get('sub'), mono=r.get('mono'), size=size)
        elif k == 'math':
            kind, v = math_kind(r['tex'])
            if kind == 'text':
                for tx, it_, sb in v: add_text(p, tx, i=it_ or base.get('i'), sub=sb, b=base.get('b'), size=size)
            elif kind == 'simple':
                v = re.sub(r'(?<=[\d\s\[(,=<>+])-(?=[\d.])', '\u2212', v) if False else v.replace('-', '\u2212')
                add_text(p, v, b=base.get('b'), i=base.get('i'), size=size)
            else:
                add_omml(p, v)
        elif k == 'cite':
            add_text(p, cr['cites'][r['cid']], b=base.get('b'), i=base.get('i'), size=size)
        elif k == 'ref':
            add_text(p, str(LABELS[r['label']][1]), b=base.get('b'), i=base.get('i'), size=size)
        elif k == 'quad': add_text(p, '\u2003', size=size)
        elif k == 'br': p.add_run().add_break()
        elif k == 'parbreak': pass
        else: raise ValueError(k)

def new_p(style, **kw):
    p = doc.add_paragraph(style=style)
    return p

# ------------------------------------------------------------------ header (page number, top right)
def add_page_field(p):
    r = p.add_run()
    for t, txt in (('begin', None), (None, ' PAGE '), ('end', None)):
        if t:
            fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), t); r._r.append(fc)
        else:
            it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = txt; r._r.append(it)
hp = sec.header.paragraphs[0]; hp.style = styles['Header']; add_page_field(hp)

# ------------------------------------------------------------------ title block (from main.tex)
TITLE = 'Complementary Threat Knowledge in Federated Android Malware Detection'
SUBTITLE = 'A Controlled-Exposure Study'
p = new_p('Title'); p.add_run(TITLE)
p = new_p('Subtitle'); p.add_run(SUBTITLE)
p = new_p('Author Block')
for n, (nm, sp) in enumerate((('Salaheddine Naslouby', '1'), ('Mohamed Lachgar', '2'), ('Hamid Hrimech', '1'))):
    if n: p.add_run('\u2003' if False else '    ')
    p.add_run(nm); add_text(p, sp, sup=True)
p = new_p('Author Affiliation'); add_text(p, '1', sup=True); p.add_run(' LAMSAD Laboratory, National School of Applied Sciences,'); p.add_run().add_break(); p.add_run('Hassan First University, Berrechid, Morocco')
p = new_p('Author Affiliation'); add_text(p, '2', sup=True); p.add_run(' L2IS Laboratory, Higher Normal School,'); p.add_run().add_break(); p.add_run('Cadi Ayyad University, Marrakech, Morocco')
p.paragraph_format.space_after = Pt(12)

# ------------------------------------------------------------------ tables
def border(cell, side, sz=8):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for e in b.findall(qn('w:' + side)): b.remove(e)
    e = OxmlElement('w:' + side)
    e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz)); e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000')
    # schema order inside tcBorders: top,left/start,bottom,right/end
    order = ['top', 'left', 'bottom', 'right']
    b.append(e)
    kids = sorted(b, key=lambda x: order.index(etree.QName(x).localname))
    for k in kids: b.remove(k)
    for k in kids: b.append(k)

def runs_text_len(runs):
    n = 0
    for r in runs:
        if r['k'] == 't': n += len(r['text'])
        elif r['k'] == 'math': n += len(r['tex']) * (1.0 if math_kind(r['tex'])[0] != 'omml' else 0.6)
        elif r['k'] == 'cite': n += len(cr['cites'][r['cid']])
        elif r['k'] == 'ref': n += 1
    return n
def longest_word(runs):
    w = 0
    for r in runs:
        if r['k'] == 't':
            for x in r['text'].split(): w = max(w, len(x))
        elif r['k'] == 'cite':
            for x in cr['cites'][r['cid']].split(): w = max(w, len(x))
    return w

def col_widths(tb, ncols):
    cols = tb['cols']; rows = tb['rows']
    maxlen = [0.0] * ncols; maxword = [0] * ncols
    for row in rows:
        ci = 0
        for c in row['cells']:
            if c['span'] == 1 and ci < ncols:
                maxlen[ci] = max(maxlen[ci], runs_text_len(c['runs']) + (3 if c['indent'] else 0)); maxword[ci] = max(maxword[ci], longest_word(c['runs']))
            ci += c['span']
    per_char = 0.064
    widths = [None] * ncols
    natural = not any(c['X'] or c['w'] for c in cols)
    fixed = 0
    for i, c in enumerate(cols):
        if c['w']: widths[i] = c['w'] * TEXT_W; fixed += widths[i]
        elif not c['X']: widths[i] = max(0.55, min(maxlen[i] * per_char + 0.24, 2.2)); fixed += widths[i]
    xs = [i for i, c in enumerate(cols) if c['X']]
    if xs:
        rem = TEXT_W - fixed
        wts = [1.0 for i in xs]; tot = sum(wts)   # tabularx: X columns share the remaining width equally (as in the LaTeX source)
        for i, wgt in zip(xs, wts): widths[i] = max(rem * wgt / tot, maxword[i] * per_char + 0.24)
        s = sum(widths); widths = [w * TEXT_W / s for w in widths]
    elif not natural:
        s = sum(widths); widths = [w * TEXT_W / s for w in widths]
    return widths, natural

# Campaign 2: roomier cell padding (was 20/60 twips) for readability
CELL_PAD_V, CELL_PAD_H = 45, 100
CMID_TRIM = 100   # twips, emulates LaTeX \\cmidrule(lr) kern so adjacent spanner rules do not run together

def add_table(b):
    tb = b['table']; rows = tb['rows']; tb_has_note = bool(b.get('note'))
    ncols = max(sum(c['span'] for c in r['cells']) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.autofit = False
    tblPr = t._tbl.tblPr
    widths, natural = col_widths(tb, ncols)
    total = sum(widths)
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center' if natural else 'left'); tblPr.append(jc)
    for e in tblPr.findall(qn('w:tblW')): tblPr.remove(e)
    tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), str(int(total * 1440))); tw.set(qn('w:type'), 'dxa'); tblPr.append(tw)
    # cell margins
    mar = OxmlElement('w:tblCellMar')
    for side, w in (('top', CELL_PAD_V), ('left', CELL_PAD_H), ('bottom', CELL_PAD_V), ('right', CELL_PAD_H)):
        e = OxmlElement('w:' + side); e.set(qn('w:w'), str(w)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tblPr.append(mar)
    # schema order of tblPr children
    order = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook']
    kids = sorted(list(tblPr), key=lambda x: order.index(etree.QName(x).localname))
    for k in kids: tblPr.remove(k)
    for k in kids: tblPr.append(k)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths): gc.set(qn('w:w'), str(int(w * 1440)))
    # header rows = rows before first midrule
    hdr_n = 0
    for ri, row in enumerate(rows):
        if ri > 0 and any(r.startswith('\\midrule') for r in row['rules_before']): hdr_n = ri; break
    for ri, row in enumerate(rows):
        tr = t.rows[ri]._tr
        trPr = tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit'); trPr.append(cs)
        if ri < hdr_n:
            th = OxmlElement('w:tblHeader'); trPr.append(th)
        ci = 0
        for c in row['cells']:
            cell = t.cell(ri, ci)
            if c['span'] > 1: cell = cell.merge(t.cell(ri, ci + c['span'] - 1))
            cell.width = Inches(sum(widths[ci:ci + c['span']]))
            p = cell.paragraphs[0]; p.style = styles['Table Text']
            p.alignment = {'l': WD_ALIGN_PARAGRAPH.LEFT, 'c': WD_ALIGN_PARAGRAPH.CENTER, 'r': WD_ALIGN_PARAGRAPH.RIGHT}[c['align']]
            if c['indent']: p.paragraph_format.left_indent = Inches(0.15)
            if ri < len(rows) - 1 or tb_has_note: p.paragraph_format.keep_with_next = True
            render_runs(p, c['runs'])
            # rules
            for rule in row['rules_before']:
                if rule.startswith('\\toprule') or rule.startswith('\\midrule'): border(cell, 'top', 12 if rule.startswith('\\toprule') else 6)
                pass   # cmidrules are drawn as trimmed paragraph borders on the spanner cell of the previous row (below)
            if ri == len(rows) - 1 and any(r.startswith('\\bottomrule') for r in tb['bottom_rules']): border(cell, 'bottom', 12)
            # the previous row's trailing rules (midrule after the row) are stored as rules_before of next row via pending_rule
            ci += c['span']
    for ri, row in enumerate(rows):
        for rule in row['rules_before']:
            m = re.match(r'\\cmidrule(\(([lr]+)\))?\{(\d+)-(\d+)\}', rule)
            if not m or ri == 0: continue
            kern, a, b2 = (m.group(2) or ''), int(m.group(3)) - 1, int(m.group(4)) - 1
            ci = 0; target = None
            for c in rows[ri - 1]['cells']:
                if ci == a and ci + c['span'] - 1 == b2: target = (ri - 1, ci); break
                ci += c['span']
            assert target, ('cmidrule without matching spanner', rule)
            cell = t.cell(*target); pp = cell.paragraphs[0]
            pPr = pp._p.get_or_add_pPr()
            bd = OxmlElement('w:pBdr'); bt = OxmlElement('w:bottom')
            for k_, v_ in (('val', 'single'), ('sz', '4'), ('space', '1'), ('color', '000000')): bt.set(qn('w:' + k_), v_)
            bd.append(bt)
            # schema order: pBdr after keepNext/keepLines/pageBreakBefore..., before spacing/ind/jc
            anchor = None
            for tag in ('w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:jc'):
                anchor = pPr.find(qn(tag))
                if anchor is not None: break
            if anchor is not None: anchor.addprevious(bd)
            else: pPr.append(bd)
            pp.paragraph_format.left_indent = Emu(CMID_TRIM * 635) if 'l' in kern else None
            pp.paragraph_format.right_indent = Emu(CMID_TRIM * 635) if 'r' in kern else None
    return t

def clean_after_cmidrule_issue(rows): pass

# ------------------------------------------------------------------ figures
FIG_DIR = f'{M}/staging/fig_png'
os.makedirs(FIG_DIR, exist_ok=True)
def fig_png(img):
    name = os.path.splitext(os.path.basename(img))[0]
    out = f'{FIG_DIR}/{name}.png'
    if not os.path.exists(out):
        d = pymupdf.open(f'{SRC}/{img}'); pix = d[0].get_pixmap(dpi=600, alpha=False); pix.save(out)
    return out

def add_note(runs_, label='Note.'):
    p = new_p('Table Note'); add_text(p, label, i=True); p.add_run(' '); render_runs(p, runs_)

CAPTION_LAYOUT = os.environ.get('CAPTION_LAYOUT', 'igi')   # 'igi' = single line 'Figure 1. Title' (IGI image guide); 'apa' = number line + title line
def add_caption(kind, num, runs_):
    st = 'Table Caption' if kind == 'Table' else 'Figure Caption'
    if CAPTION_LAYOUT == 'apa':
        p = new_p(st); add_text(p, f'{kind} {num}', b=True); p.paragraph_format.keep_with_next = True
        p = new_p(st); render_runs(p, runs_, base={'i': True})
        return p
    p = new_p(st)
    add_text(p, f'{kind} {num}.', b=True); p.add_run(' '); render_runs(p, runs_, base={'i': True})
    return p

# ------------------------------------------------------------------ float deferral (emulates LaTeX float placement; tuned from Word renders)
DEFER_PATH = f'{M}/staging/float_defer.json'
defer = json.load(open(DEFER_PATH)) if os.path.exists(DEFER_PATH) else {}
blocks = list(ir['blocks'])
for key, k in defer.items():
    kind, num = key.split()
    idx = next(i for i, b in enumerate(blocks) if b['type'] == kind.lower() and b['number'] == int(num))
    fl = blocks.pop(idx); moved = 0; j = idx
    while moved < k and j < len(blocks) and blocks[j]['type'] in ('para', 'list', 'equation', 'heading'):
        if blocks[j]['type'] == 'para': moved += 1
        j += 1
    while j < len(blocks) and blocks[j - 1]['type'] == 'heading': j += 1   # never leave a heading stranded above the float
    blocks.insert(j, fl)
ir['blocks'] = blocks
# ------------------------------------------------------------------ blocks
refs_done = False
GAP = {'next': False}
_orig_new_p = new_p
def new_p(style, **kw):
    p = _orig_new_p(style, **kw)
    if GAP['next']:
        p.paragraph_format.space_before = Pt(14); GAP['next'] = False
    return p
for bi, b in enumerate(ir['blocks']):
    t = b['type']
    if t == 'heading':
        p = new_p(f"Heading {b['level']}"); render_runs(p, b['runs'])
    elif t == 'para':
        is_abs = bi == 1
        style = 'Abstract Text' if is_abs else ('Body Text No Indent' if b['noindent'] else 'Normal')
        # key terms: paragraphs after the Key Terms heading are noindent already
        p = new_p(style); render_runs(p, b['runs'])
    elif t == 'list':
        for n, it in enumerate(b['items']):
            if b['kind'] == 'enumerate':
                p = new_p('List Number')
                # real Word numbering from template's List Number style
                render_runs(p, it['runs'])
            else:
                p = new_p('List Item')
                if it['label']: render_runs(p, it['label'], base={'b': True}); p.add_run(' ')
                render_runs(p, it['runs'])
    elif t == 'equation':
        for l in b['lines']:
            p = new_p('Equation'); p.add_run('\t'); add_omml(p, l['tex'], display=True); p.add_run('\t(%d)' % l['number'])
    elif t == 'table':
        add_caption('Table', b['number'], b['caption'])
        add_table(b)
        if b.get('note'): add_note(b['note'])
        else:
            GAP['next'] = True
    elif t == 'figure':
        add_caption('Figure', b['number'], b['caption'])
        png = fig_png(b['image'])
        p = new_p('Figure'); r = p.add_run(); r.add_picture(png, width=Inches(TEXT_W))
        # alt text = caption text (no new content)
        cap_txt = ''.join(x.get('text', '') for x in b['caption'])
        for dp in r._r.xpath('.//wp:docPr'): dp.set('descr', f"Figure {b['number']}. {cap_txt}"); dp.set('name', f"Figure {b['number']}")
        if b.get('note'):
            p.paragraph_format.keep_with_next = True
            add_note(b['note'])
    elif t == 'bibliography':
        p = new_p('Heading 1'); p.add_run('References'); p.paragraph_format.page_break_before = True   # Campaign 2: APA — References start on a new page
        for e in cr['refs']:
            p = new_p('Reference')
            for r in e['runs']: add_text(p, r['text'], i=r['i'])
    else: raise ValueError(t)

# ------------------------------------------------------------------ properties / settings
cp = doc.core_properties
cp.author = ''; cp.last_modified_by = ''; cp.title = TITLE; cp.subject = ''; cp.keywords = ''; cp.comments = ''; cp.category = ''
import datetime
cp.created = datetime.datetime(2026, 12, 12, 12, 0, 0); cp.modified = datetime.datetime(2026, 12, 12, 12, 0, 0); cp.revision = 1
settings = doc.settings.element
cm = settings.find(qn('w:clrSchemeMapping'))
dn = OxmlElement('w:doNotAutoCompressPictures')
if cm is not None: cm.addnext(dn)
# compatibility mode 15
compat = settings.find(qn('w:compat'))
if compat is None:
    compat = OxmlElement('w:compat'); settings.append(compat)
for cs in compat.findall(qn('w:compatSetting')):
    if cs.get(qn('w:name')) == 'compatibilityMode': compat.remove(cs)
cs = OxmlElement('w:compatSetting'); cs.set(qn('w:name'), 'compatibilityMode'); cs.set(qn('w:uri'), 'http://schemas.microsoft.com/office/word'); cs.set(qn('w:val'), '15'); compat.append(cs)
out = sys.argv[1]
os.makedirs(os.path.dirname(out), exist_ok=True)
doc.save(out)
print('saved', out, hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
