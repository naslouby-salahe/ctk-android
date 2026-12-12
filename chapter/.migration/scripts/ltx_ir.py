#!/usr/bin/env python3
"""LaTeX (chapter/latex) -> structured intermediate representation (IR).

Read-only on the source tree. Output: staging/ir.json (+ baseline stats).
The IR is the single authority consumed by build_docx.py and by the fidelity audits.
Block types: heading, para, equation, list, table, figure, title (hard-coded from main.tex), bibliography, keyterms.
Inline runs: {'k':'t',text,b,i,sup,sub,mono} {'k':'math',tex} {'k':'cite',kind,keys,post} {'k':'ref',label}
"""
import json, re, sys, os
SRC = '/home/naslouby/Projects/ctk-android/chapter/latex'
OUT = '/home/naslouby/Projects/ctk-android/chapter/.migration/staging/ir.json'

# ------------------------------------------------------------------ reading
def strip_comments(s):
    return re.sub(r'(?<!\\)%.*', '', s)

def read_tex(name):
    s = strip_comments(open(os.path.join(SRC, name), encoding='utf-8').read())
    return s

def expand_inputs(s):
    def rep(m):
        n = m.group(1)
        return expand_inputs(read_tex(n if n.endswith('.tex') else n + '.tex'))
    return re.sub(r'\\input\{([^}]+)\}', rep, s)

# ------------------------------------------------------------------ brace helpers
def group(s, i):
    """s[i]=='{' -> (content, index after closing)"""
    assert s[i] == '{', s[i:i+20]
    d = 0; j = i
    while j < len(s):
        c = s[j]
        if c == '\\': j += 2; continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return s[i+1:j], j+1
        j += 1
    raise ValueError('unbalanced: ' + s[i:i+60])

def opt(s, i):
    """optional [..] at s[i]; returns (content|None, new index)"""
    if i < len(s) and s[i] == '[':
        d = 0; j = i
        while j < len(s):
            if s[j] == '{': d += 1
            elif s[j] == '}': d -= 1
            elif s[j] == ']' and d == 0: return s[i+1:j], j+1
            j += 1
    return None, i

GREEK = {'alpha':'α','beta':'β','tau':'τ','rho':'ρ','mu':'μ','Delta':'Δ','pm':'±','in':'∈','sum':'∑','sigma':'σ','delta':'δ','lambda':'λ','theta':'θ','chi':'χ','epsilon':'ε'}

# ------------------------------------------------------------------ inline
class Ctx:
    def __init__(self): self.warn = []

def norm_text(t):
    t = t.replace('---', '\u2014').replace('--', '\u2013')
    t = t.replace('``', '\u201c').replace("''", '\u201d').replace('`', '\u2018').replace("'", '\u2019')
    t = t.replace('~', '\u00a0')
    return t

SIMPLE_MATH = re.compile(r'^[\s\d.,+\-\[\]()<>=|%]*$')

def inline(s, ctx, st=None):
    st = dict(st or {})
    runs = []; buf = []
    def flush():
        if buf:
            t = ''.join(buf); buf.clear()
            t = re.sub(r'[ \t\r\n]+', ' ', t)
            if t: runs.append(dict(k='t', text=norm_text(t), **{k: v for k, v in st.items() if v}))
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            m = re.match(r'\\([a-zA-Z]+)\*?', s[i:])
            if not m:
                n = s[i+1:i+2]
                if n == '(':
                    j = s.index('\\)', i)
                    flush(); runs.append(dict(k='math', tex=s[i+2:j].strip())); i = j + 2; continue
                if n in '%&_$#{}': buf.append(n); i += 2; continue
                if n == ' ': buf.append(' '); i += 2; continue
                if n == ',': buf.append('\u2009'); i += 2; continue
                if n == '\\': flush(); runs.append(dict(k='br')); i += 2; continue
                ctx.warn.append('unknown escape ' + s[i:i+6]); i += 2; continue
            cmd = m.group(1); i += len(m.group(0))
            def arg():
                nonlocal i
                while i < len(s) and s[i] in ' \n': i += 1
                a, i = group(s, i); return a
            if cmd in ('textbf', 'textit', 'emph', 'texttt', 'textsuperscript'):
                a = arg(); flush()
                key = {'textbf': 'b', 'textit': 'i', 'emph': 'i', 'texttt': 'mono', 'textsuperscript': 'sup'}[cmd]
                nst = dict(st); nst[key] = True
                runs.extend(inline(a, ctx, nst))
            elif cmd in ('parencite', 'textcite'):
                pre, i2 = opt(s, i); i = i2
                post, i2 = opt(s, i)
                if post is not None: i = i2
                else: post, pre = pre, None
                keys = arg().split(',')
                flush(); runs.append(dict(k='cite', kind='paren' if cmd == 'parencite' else 'text', keys=[k.strip() for k in keys], post=norm_text(post) if post else None))
            elif cmd == 'ref':
                a = arg(); flush(); runs.append(dict(k='ref', label=a))
            elif cmd == 'href':
                u = arg(); t = arg(); flush(); sub_ = inline(t, ctx, st)
                for r_ in sub_: r_['url'] = u
                runs.extend(sub_)
            elif cmd == 'url':
                u = arg(); flush(); runs.append(dict(k='t', text=u, url=u))
            elif cmd == 'quad': flush(); runs.append(dict(k='quad'))
            elif cmd in ('smallskip', 'medskip', 'noindent', 'par', 'raggedright', 'centering', 'small', 'footnotesize',
                         'arraybackslash', 'FloatBarrier', 'addlinespace', 'label'):
                if cmd == 'label': arg()
                if cmd == 'par': flush(); runs.append(dict(k='parbreak'))
            elif cmd in GREEK: buf.append(GREEK[cmd])
            else:
                ctx.warn.append('unhandled inline command \\' + cmd);
        elif c == '$':
            j = s.index('$', i + 1)
            flush(); runs.append(dict(k='math', tex=s[i+1:j].strip())); i = j + 1; continue
        else:
            buf.append(c); i += 1; continue
    flush()
    return runs

def merge_ws(runs):
    """tidy leading/trailing whitespace of a run list"""
    while runs and runs[0].get('k') == 't' and not runs[0]['text'].strip(): runs.pop(0)
    while runs and runs[-1].get('k') == 't' and not runs[-1]['text'].strip(): runs.pop()
    if runs and runs[0].get('k') == 't': runs[0]['text'] = runs[0]['text'].lstrip()
    if runs and runs[-1].get('k') == 't': runs[-1]['text'] = runs[-1]['text'].rstrip()
    return runs

# ------------------------------------------------------------------ tables
def parse_colspec(spec):
    spec = re.sub(r'@\{[^}]*\}', '', spec)
    # expand *{n}{...}
    while True:
        m = re.search(r'\*\{(\d+)\}\{', spec)
        if not m: break
        n = int(m.group(1)); inner, e = group(spec, m.end() - 1)
        spec = spec[:m.start()] + inner * n + spec[e:]
    cols = []; i = 0; frac = None
    while i < len(spec):
        c = spec[i]
        if c == '>':
            _, i = group(spec, i + 1); continue
        if c in 'lcrX': cols.append({'a': {'l': 'l', 'c': 'c', 'r': 'r', 'X': 'l'}[c], 'X': c == 'X', 'w': None}); i += 1
        elif c == 'p':
            w, i = group(spec, i + 1)
            m = re.match(r'\s*([\d.]+)\\(?:text|line)width', w)
            cols.append({'a': 'l', 'X': False, 'w': float(m.group(1)) if m else None})
        else: i += 1
    return cols

def parse_table(body, ctx):
    m = re.search(r'\\begin\{(tabularx|tabular)\}', body)
    kind = m.group(1); i = m.end()
    if kind == 'tabularx': _, i = group(body, i)  # width
    spec, i = group(body, i)
    end = body.index('\\end{' + kind + '}')
    inner = body[i:end]
    cols = parse_colspec(spec)
    rows = []; pending_rule = []
    # split rows on \\ outside braces
    parts = []; d = 0; cur = []; j = 0
    while j < len(inner):
        ch = inner[j]
        if ch == '{': d += 1
        elif ch == '}': d -= 1
        if ch == '\\' and inner[j:j+2] == '\\\\' and d == 0:
            parts.append(''.join(cur)); cur = []; j += 2; continue
        if ch == '\\': cur.append(inner[j:j+2]); j += 2; continue
        cur.append(ch); j += 1
    parts.append(''.join(cur))
    rule_before = None; rules_after_last = []
    out_rows = []
    for p in parts:
        # extract rule commands
        rules = []
        for rm in re.finditer(r'\\(toprule|midrule|bottomrule|cmidrule\([^)]*\)\{[^}]*\}|addlinespace)', p):
            rules.append(rm.group(0))
        txt = re.sub(r'\\(toprule|midrule|bottomrule|addlinespace)', '', p)
        txt = re.sub(r'\\cmidrule(\([^)]*\))?\{[^}]*\}', '', txt)
        if not txt.strip():
            if out_rows is not None: pending_rule += rules
            continue
        # split cells on & outside braces
        cells = []; d = 0; cur = []; k = 0
        while k < len(txt):
            ch = txt[k]
            if ch == '{': d += 1
            elif ch == '}': d -= 1
            if ch == '\\': cur.append(txt[k:k+2]); k += 2; continue
            if ch == '&' and d == 0: cells.append(''.join(cur)); cur = []; k += 1; continue
            cur.append(ch); k += 1
        cells.append(''.join(cur))
        row = {'rules_before': pending_rule + rules[:0], 'cells': []}
        # rules that appear at the start of this part (before text) vs end are all in `rules`; positional split:
        lead = re.match(r'\s*((?:\\(?:toprule|midrule|addlinespace|cmidrule(?:\([^)]*\))?\{[^}]*\})\s*)*)', p).group(1)
        row['rules_before'] = pending_rule + re.findall(r'\\(?:toprule|midrule|addlinespace|cmidrule(?:\([^)]*\))?\{[^}]*\})', lead)
        trail = p[len(lead):]
        pending_rule = re.findall(r'\\(?:midrule|bottomrule|addlinespace|cmidrule(?:\([^)]*\))?\{[^}]*\})', re.sub(r'^.*?(?=(\\(midrule|bottomrule|addlinespace|cmidrule)))', '', trail, flags=re.S)) if re.search(r'\\(midrule|bottomrule|addlinespace|cmidrule)', trail) else []
        ci = 0
        for c in cells:
            c = c.strip()
            span = 1; align = None
            mm = re.match(r'\\multicolumn\{(\d+)\}\{([^}]*(?:\{[^}]*\})?[^}]*)\}', c)
            if mm:
                span = int(mm.group(1)); spec_a = mm.group(2)
                align = 'c' if 'c' in spec_a.replace('@', '') else ('r' if 'r' in spec_a else 'l')
                _, e = group(c, c.index('{', mm.start() + len('\\multicolumn{' + mm.group(1) + '}')))
                c = c[e:].strip()
                if c.startswith('{'): c, _ = group(c, 0)
            runs = merge_ws(inline(c, ctx))
            indent = bool(runs and runs[0]['k'] == 'quad')
            if indent: runs = merge_ws(runs[1:])
            colinfo = cols[ci] if ci < len(cols) else {'a': 'l'}
            row['cells'].append({'runs': runs, 'span': span, 'align': align or colinfo['a'], 'indent': indent})
            ci += span
        out_rows.append(row)
    trailing = pending_rule
    return {'cols': cols, 'rows': out_rows, 'bottom_rules': trailing}

# ------------------------------------------------------------------ equations
def parse_align(body):
    """returns list of (tex, label) lines for align env"""
    lines = []
    d = 0; cur = []; j = 0
    while j < len(body):
        ch = body[j]
        if body[j:j+2] == '\\\\' and d == 0: lines.append(''.join(cur)); cur = []; j += 2; continue
        if ch == '{': d += 1
        elif ch == '}': d -= 1
        cur.append(ch); j += 1
    lines.append(''.join(cur))
    out = []
    for l in lines:
        if not l.strip(): continue
        lab = re.search(r'\\label\{([^}]*)\}', l)
        tex = re.sub(r'\\label\{[^}]*\}', '', l).replace('&', '')
        tex = re.sub(r'\s+', ' ', tex).strip()
        out.append({'tex': tex, 'label': lab.group(1) if lab else None})
    return out

# ------------------------------------------------------------------ main block parser
def parse_blocks(s, ctx):
    blocks = []
    pos = 0
    para_buf = []  # raw text chunks of the current paragraph
    state = {'cont': False, 'noindent': False}

    def flush_para(force_cont=False):
        raw = ''.join(para_buf); para_buf.clear()
        # split into paragraphs on blank lines
        chunks = re.split(r'\n\s*\n', raw)
        first = True
        for ch in chunks:
            if not ch.strip(): continue
            noind = False
            t = ch.strip()
            if t.startswith('\\noindent'):
                noind = True; t = t[len('\\noindent'):].strip()
            runs = merge_ws(inline(t, ctx))
            # drop trailing/leading parbreaks
            runs = [r for r in runs if r['k'] != 'parbreak' or True]
            if not runs: continue
            blocks.append({'type': 'para', 'runs': runs, 'noindent': noind or (first and state['cont']), 'cont': first and state['cont']})
            first = False
        state['cont'] = False

    pat = re.compile(r'\\(begin\{(table|figure|itemize|enumerate|description|equation|align|center|spacing)\}|(sub)*section\*?\{|FloatBarrier|printbibliography|thispagestyle\{[^}]*\})')
    while True:
        m = pat.search(s, pos)
        if not m:
            para_buf.append(s[pos:]); break
        para_buf.append(s[pos:m.start()])
        tok = m.group(0)
        if tok.startswith('\\begin'):
            env = m.group(2)
            e = s.index('\\end{%s}' % env, m.end())
            body = s[m.end():e]; after = e + len('\\end{%s}' % env)
            # paragraph continuity: text before ended without blank line?
            had_blank_before = bool(re.search(r'\n\s*\n\s*$', ''.join(para_buf))) or not ''.join(para_buf).strip()
            flush_para()
            if env in ('equation', 'align'):
                if env == 'equation':
                    lab = re.search(r'\\label\{([^}]*)\}', body)
                    tex = re.sub(r'\s+', ' ', re.sub(r'\\label\{[^}]*\}', '', body)).strip()
                    blocks.append({'type': 'equation', 'lines': [{'tex': tex, 'label': lab.group(1) if lab else None}]})
                else:
                    blocks.append({'type': 'equation', 'lines': parse_align(body)})
                nxt = s[after:after + 4]
                state['cont'] = not re.match(r'[ \t]*\n[ \t]*\n', s[after:after + 20])
            elif env in ('itemize', 'enumerate', 'description'):
                items = []
                for it in re.split(r'\\item', body)[1:]:
                    lab = None; it = it.strip()
                    if it.startswith('['):
                        lab, k = opt(it, 0); it = it[k:].strip()
                    items.append({'label': merge_ws(inline(lab, ctx)) if lab else None, 'runs': merge_ws(inline(it, ctx))})
                blocks.append({'type': 'list', 'ordered': env == 'enumerate', 'kind': env, 'items': items})
                state['cont'] = not re.match(r'[ \t]*\n[ \t]*\n', s[after:after + 20])
            elif env == 'table':
                cap = re.search(r'\\caption\{', body)
                caption, _ = group(body, cap.end() - 1)
                lab = re.search(r'\\label\{([^}]*)\}', body).group(1)
                tbl = parse_table(body, ctx)
                note = None
                nm = re.search(r'\\tablenote\{', body)
                if nm:
                    n, _ = group(body, nm.end() - 1); note = merge_ws(inline(n, ctx))
                else:
                    mp = re.search(r'\\begin\{minipage\}\{[^}]*\}\\footnotesize\s*(.*?)\\end\{minipage\}', body, re.S)
                    if mp:
                        t = mp.group(1).strip()
                        t = re.sub(r'^\\textit\{Note\.\}\s*', '', t)
                        note = merge_ws(inline(t, ctx))
                blocks.append({'type': 'table', 'label': lab, 'caption': merge_ws(inline(caption, ctx)), 'table': tbl, 'note': note})
            elif env == 'figure':
                cap = re.search(r'\\caption\{', body)
                caption, _ = group(body, cap.end() - 1)
                lab = re.search(r'\\label\{([^}]*)\}', body).group(1)
                img = re.search(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', body).group(1)
                nm = re.search(r'\\tablenote\{', body)
                note = None
                if nm:
                    n, _ = group(body, nm.end() - 1); note = merge_ws(inline(n, ctx))
                blocks.append({'type': 'figure', 'label': lab, 'caption': merge_ws(inline(caption, ctx)), 'image': img, 'note': note})
            else:
                ctx.warn.append('env ignored ' + env)
            pos = after
        elif 'section' in tok:
            flush_para()
            level = tok.count('sub') + 1
            starred = '*' in tok
            title, after = group(s, m.end() - 1)
            lab = re.match(r'\s*\\label\{([^}]*)\}', s[after:])
            if lab: after += lab.end()
            blocks.append({'type': 'heading', 'level': level, 'starred': starred, 'runs': merge_ws(inline(title, ctx)), 'label': lab.group(1) if lab else None})
            pos = after
        elif tok == '\\printbibliography':
            flush_para()
            r = re.match(r'\\printbibliography(\[[^\]]*\])?', s[m.start():]); blocks.append({'type': 'bibliography'}); pos = m.start() + len(r.group(0))
        else:
            pos = m.end()
            if tok.startswith('\\thispagestyle') or tok == '\\FloatBarrier': pass
    flush_para()
    return blocks

def iter_cites(ir):
    """All cite runs in a fixed order (this order defines 'cid')."""
    def walk(runs):
        for r in runs or []:
            if r.get('k') == 'cite': yield r
    for b in ir['blocks']:
        t = b['type']
        if t == 'para' or t == 'heading': yield from walk(b['runs'])
        elif t == 'list':
            for it in b['items']:
                yield from walk(it['label']); yield from walk(it['runs'])
        elif t in ('table', 'figure'):
            yield from walk(b['caption'])
            if t == 'table':
                for row in b['table']['rows']:
                    for c in row['cells']: yield from walk(c['runs'])
            yield from walk(b.get('note'))

def main():
    ctx = Ctx()
    main_tex = read_tex('main.tex')
    body = main_tex[main_tex.index('\\end{center}') + len('\\end{center}'):main_tex.index('\\end{document}')]
    body = expand_inputs(body)
    body = body.replace('\\begin{spacing}{1.02}', '').replace('\\end{spacing}', '')
    # AI disclosure heading is a \section* in main.tex: handled by generic parser.
    blocks = parse_blocks(body, ctx)
    # Key-terms parsing: paragraphs starting with \noindent\textbf{Term.} Definition
    # numbering
    cnt = {'sec': 0, 'sub': 0, 'tab': 0, 'fig': 0, 'eq': 0}; labels = {}
    for b in blocks:
        if b['type'] == 'heading':
            if b['level'] == 1 and not b['starred']: cnt['sec'] += 1; cnt['sub'] = 0; b['number'] = str(cnt['sec']);
            elif b['level'] == 2 and not b['starred']: cnt['sub'] += 1; b['number'] = f"{cnt['sec']}.{cnt['sub']}"
            if b.get('label'): labels[b['label']] = ('Section', b.get('number'))
        elif b['type'] == 'table': cnt['tab'] += 1; b['number'] = cnt['tab']; labels[b['label']] = ('Table', cnt['tab'])
        elif b['type'] == 'figure': cnt['fig'] += 1; b['number'] = cnt['fig']; labels[b['label']] = ('Figure', cnt['fig'])
        elif b['type'] == 'equation':
            for l in b['lines']:
                cnt['eq'] += 1; l['number'] = cnt['eq']
                if l['label']: labels[l['label']] = ('Equation', cnt['eq'])
    ir = {'blocks': blocks, 'labels': labels, 'warnings': ctx.warn, 'counts': cnt}
    for n, r in enumerate(iter_cites(ir)): r['cid'] = n
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(ir, open(OUT, 'w'), indent=1, ensure_ascii=False)
    print('blocks', len(blocks), 'counts', cnt, 'warnings', len(set(ctx.warn)))
    for w in sorted(set(ctx.warn)): print('  WARN', w)
    from collections import Counter
    print(Counter(b['type'] for b in blocks))

if __name__ == '__main__':
    main()
