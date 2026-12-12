import re
SIMPLE = re.compile(r'^[\s\d.,+\-\[\]()<>=|%]*$')
GREEK_T = {'alpha': '\u03b1', 'rho': '\u03c1', 'tau': '\u03c4', 'mu': '\u03bc', 'pm': '\u00b1'}
def simple_math_runs(tex):
    """Tiny typed-in-Word equation renderer (IGI math guide allows simple expressions typed directly, Latin variables italic).
    Returns [(text, italic, sub)] or None when the expression needs a real equation object."""
    t = tex.strip(); out = []; i = 0; prev_operand = False
    def sub_content(c):
        r = []; j = 0
        while j < len(c):
            m = re.match(r'\\mathrm\{([^}]*)\}', c[j:])
            if m: r.append((m.group(1), False, True)); j += m.end(); continue
            ch = c[j]
            if ch.isalpha(): r.append((ch, True, True))
            elif ch.isdigit() or ch == ',': r.append((ch, False, True))
            else: return None
            j += 1
        return r
    while i < len(t):
        c = t[i]
        if c == ' ': i += 1; continue
        m = re.match(r'\\(alpha|rho|tau|mu|pm)\b', t[i:])
        if m:
            g = m.group(1)
            if g == 'pm': out.append(('\u00b1', False, False)); prev_operand = False
            else: out.append((GREEK_T[g], True, False)); prev_operand = True
            i += m.end(); continue
        if c == '\\': return None
        if c in '^{}': return None
        if c.isalpha():
            out.append((c, True, False)); i += 1; prev_operand = True
            if i < len(t) and t[i] == '_':
                i += 1
                if i < len(t) and t[i] == '{':
                    d_ = 0; j = i
                    while True:
                        d_ += (t[j] == '{') - (t[j] == '}')
                        if d_ == 0: break
                        j += 1
                    sc = sub_content(t[i + 1:j]); i = j + 1
                else: sc = sub_content(t[i]); i += 1
                if sc is None: return None
                out.extend(sc)
            continue
        if c.isdigit() or c == '.': out.append((c, False, False)); i += 1; prev_operand = True; continue
        if c == '=': out.append((' = ', False, False)); i += 1; prev_operand = False; continue
        if c in '+-':
            op = '\u2212' if c == '-' else '+'
            out.append(((' ' + op + ' ') if prev_operand else op, False, False)); i += 1; prev_operand = False; continue
        if c in '/(),': out.append((c, False, False)); i += 1; prev_operand = c == ')'; continue
        return None
    return out

def math_kind(tex):
    t = tex.replace('\\;', ' ')
    if SIMPLE.match(t): return ('simple', t)
    r = simple_math_runs(tex)
    if r is not None: return ('text', r)
    return ('omml', tex)
