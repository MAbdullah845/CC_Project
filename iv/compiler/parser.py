from .grammar import analyze
FIRST = analyze()['first']
LV = [['||'], ['&&'], ['==', '!='], ['<', '>', '<=', '>='], ['+', '-'], ['*', '/', '%']]

class N:
    def __init__(s, k, label, c, tok, **x):
        s.k, s.label, s.c, s.tok, s.ty, s.sym = k, label, c, tok, None, None
        s.__dict__.update(x)
    def to_dict(s):
        return dict(kind=s.k, label=s.label, type=s.ty, line=s.tok.line if s.tok else None,
                    column=s.tok.col if s.tok else None, children=[c.to_dict() for c in s.c])

class ParseError(Exception):
    def __init__(s, exp, tok):
        s.exp, s.tok = exp, tok
        s.msg = "Expected " + " or ".join(f"'{e}'" for e in exp) + f" but found '{tok.lex or 'end of input'}'"
        super().__init__(s.msg)

def parse(T, trace=None):
    tr = trace if trace is not None else []
    p = [0]
    def pk(): return T[p[0]]
    def eat(t):
        if pk().type != t:
            raise ParseError([t], pk())
        tok = pk(); tr.append(f"match {t}"); p[0] += 1
        return tok
    def prim():
        t = pk(); y = t.type
        if y in ('intlit', 'floatlit'):
            eat(y); return N('Lit', t.lex, [], t, ty='int' if y == 'intlit' else 'float')
        if y in ('true', 'false'):
            eat(y); return N('Lit', t.lex, [], t, ty='bool')
        if y == 'id':
            eat('id'); return N('Id', t.lex, [], t)
        if y == '(':
            eat('('); e = ex(); eat(')'); return e
        raise ParseError(sorted(FIRST['Prim']), t)
    def un():
        t = pk()
        if t.type in ('!', '-'):
            eat(t.type); return N('Un', t.lex, [un()], t, op=t.lex)
        return prim()
    def bin_(i):
        if i == len(LV):
            return un()
        l = bin_(i + 1)
        while pk().type in LV[i]:
            o = eat(pk().type); r = bin_(i + 1); l = N('Bin', o.lex, [l, r], o, op=o.lex)
        return l
    def ex(): return bin_(0)
    def blk():
        o = eat('{'); c = []
        while pk().type not in ('}', '$'):
            c.append(stmt())
        eat('}'); return N('Block', '{ }', c, o)
    def stmt():
        t = pk(); y = t.type
        if y in ('int', 'float', 'bool'):
            eat(y); i = eat('id'); init = []
            if pk().type == '=':
                eat('='); init = [ex()]
            eat(';'); return N('Decl', f"{y} {i.lex}", init, i, name=i.lex, ty0=y)
        if y == 'id':
            i = eat('id'); eat('='); e = ex(); eat(';'); return N('Assign', i.lex + ' =', [e], i, name=i.lex)
        if y == 'print':
            k = eat('print'); eat('('); e = ex(); eat(')'); eat(';'); return N('Print', 'print', [e], k)
        if y == 'if':
            k = eat('if'); eat('('); c = ex(); eat(')'); b = blk(); e = []
            if pk().type == 'else':
                eat('else'); e = [blk()]
            return N('If', 'if', [c, b] + e, k)
        if y == 'while':
            k = eat('while'); eat('('); c = ex(); eat(')'); return N('While', 'while', [c, blk()], k)
        if y == '{':
            return blk()
        raise ParseError(sorted(FIRST['Stmt']), t)
    c = []
    while pk().type != '$':
        c.append(stmt())
    return N('Program', 'program', c, T[0])
