from .runtime import isc

def gen(ast):
    code, cnt = [], {'t': 0, 'L': 0}
    def new(p): cnt[p] += 1; return f"{p}{cnt[p]}"
    def em(op, a1=None, a2=None, res=None, n=None):
        code.append(dict(op=op, a1=a1, a2=a2, res=res, line=n.tok.line if n is not None and n.tok else None))
    def g(n):
        if n.k == 'Lit': return n.label
        if n.k == 'Id': return n.sym['uid']
        if n.k == 'Un':
            a = g(n.c[0]); r = new('t'); em('not' if n.op == '!' else 'neg', a, None, r, n); return r
        a = g(n.c[0]); b = g(n.c[1]); r = new('t'); em(n.op, a, b, r, n); return r
    def cv(n, ty):
        v = g(n)
        if ty == 'float' and n.ty == 'int':
            if isc(v): return v + '.0'
            r = new('t'); em('tof', v, None, r, n); return r
        return v
    def s(n):
        k = n.k
        if k == 'Decl':
            d = {'float': '0.0', 'bool': 'false'}.get(n.sym['type'], '0')
            em('=', cv(n.c[0], n.sym['type']) if n.c else d, None, n.sym['uid'], n)
        elif k == 'Assign': em('=', cv(n.c[0], n.sym['type']), None, n.sym['uid'], n)
        elif k == 'Print': em('print', g(n.c[0]), None, None, n)
        elif k == 'If':
            c = g(n.c[0]); a, b = new('L'), new('L'); em('iffalse', c, None, a, n); s(n.c[1])
            if len(n.c) > 2:
                em('goto', res=b); em('label', res=a); s(n.c[2]); em('label', res=b)
            else: em('label', res=a)
        elif k == 'While':
            a, b = new('L'), new('L'); em('label', res=a); c = g(n.c[0]); em('iffalse', c, None, b, n)
            s(n.c[1]); em('goto', res=a); em('label', res=b)
        else: [s(x) for x in n.c]
    s(ast)
    return code

def fmt(q):
    o = q['op']
    if o == 'label': return q['res'] + ':'
    if o == 'goto': return 'goto ' + q['res']
    if o == 'iffalse': return f"ifFalse {q['a1']} goto {q['res']}"
    if o == 'print': return 'print ' + q['a1']
    if o == '=': return f"{q['res']} = {q['a1']}"
    if o == 'neg': return f"{q['res']} = - {q['a1']}"
    if o == 'not': return f"{q['res']} = ! {q['a1']}"
    if o == 'tof': return f"{q['res']} = float({q['a1']})"
    return f"{q['res']} = {q['a1']} {o} {q['a2']}"

def quad(q): return ['assign' if q['op'] == '=' else q['op'], q['a1'] or '-', q['a2'] or '-', q['res'] or '-']
