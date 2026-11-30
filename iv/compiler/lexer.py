import re
KW = {'int', 'float', 'bool', 'if', 'else', 'while', 'print', 'true', 'false'}
RE = re.compile(r"\s+|//[^\n]*|\d+\.\d+|\d+|[A-Za-z_]\w*|\|\||&&|==|!=|<=|>=|[-+*/%<>=!(){};]")

class Tok:
    def __init__(s, type, lex, off, line, col, cat):
        s.type, s.lex, s.off, s.end, s.line, s.col, s.cat = type, lex, off, off + len(lex), line, col, cat
    def to_dict(s):
        return dict(type=s.type, lexeme=s.lex, line=s.line, column=s.col, start=s.off, end=s.end, category=s.cat)

def diag(phase, sev, code, msg, t):
    return dict(phase=phase, severity=sev, code=code, message=msg, line=t.line, column=t.col, start=t.off, end=t.end)

def lex(src):
    toks, ds, i = [], [], 0
    def mk(ty, l, o, c):
        b = src[:o]
        return Tok(ty, l, o, b.count('\n') + 1, o - b.rfind('\n'), c)
    while i < len(src):
        m = RE.match(src, i)
        if not m:
            ds.append(diag('lexical', 'error', 'E101', f"Invalid character '{src[i]}'", mk('?', src[i], i, 'error')))
            i += 1
            continue
        s, off = m.group(), i
        i = m.end()
        if s[0].isspace() or s.startswith('//'):
            continue
        if s[0].isdigit():
            ty, cat = ('floatlit' if '.' in s else 'intlit'), 'literal'
            if i < len(src) and (src[i].isalpha() or src[i] in '_.'):
                ds.append(diag('lexical', 'error', 'E102', f"Malformed number '{s}{src[i]}'", mk(ty, s, off, cat)))
        elif s[0].isalpha() or s[0] == '_':
            ty, cat = (s, 'keyword') if s in KW else ('id', 'identifier')
        else:
            ty, cat = s, ('punctuation' if s in '(){};' else 'operator')
        toks.append(mk(ty, s, off, cat))
    toks.append(mk('$', '', len(src), 'eof'))
    return toks, ds
