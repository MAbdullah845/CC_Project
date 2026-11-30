from .lexer import diag

def analyze(ast):
    D, sc, rows, cnt = [], [{}], [], {}
    E = lambda c, m, t: D.append(diag('semantic', 'error', c, m, t))
    num = lambda t: t in ('int', 'float')
    def lk(n):
        for s in reversed(sc):
            if n in s:
                return s[n]
    def ex(n):
        k = n.k
        if k == 'Lit':
            t = n.ty
        elif k == 'Id':
            s = lk(n.label)
            if not s:
                E('E201', f"'{n.label}' is not declared. Declare it first, for example: int {n.label} = 0;", n.tok); t = 'error'
            else:
                n.sym = s; t = s['type']
                if not s['initialized']:
                    D.append(diag('semantic', 'warning', 'W301', f"'{n.label}' may be used before it is initialized", n.tok))
        elif k == 'Un':
            a = ex(n.c[0]); ok = (a == 'bool') if n.op == '!' else num(a)
            if a == 'error' or ok:
                t = a
            else:
                E('E203', f"Operator '{n.op}' cannot be applied to {a}", n.tok); t = 'error'
        else:
            a, b = ex(n.c[0]), ex(n.c[1]); o = n.op
            if 'error' in (a, b):
                t = 'error'
            else:
                if o in ('+', '-', '*', '/'): ok = num(a) and num(b); r = 'float' if 'float' in (a, b) else 'int'
                elif o == '%': ok = a == b == 'int'; r = 'int'
                elif o in ('<', '>', '<=', '>='): ok = num(a) and num(b); r = 'bool'
                elif o in ('==', '!='): ok = a == b or (num(a) and num(b)); r = 'bool'
                else: ok = a == b == 'bool'; r = 'bool'
                if ok:
                    t = r
                else:
                    E('E202', f"Operator '{o}' cannot be applied to {a} and {b}", n.tok); t = 'error'
        n.ty = t
        return t
    def cmp(n, s, t):
        if t != 'error' and t != s['type'] and not (s['type'] == 'float' and t == 'int'):
            E('E204', f"Cannot assign {t} to {s['type']} variable '{s['name']}'", n.tok)
    def cond(n):
        t = ex(n)
        if t not in ('error', 'bool'):
            E('E205', f"Condition must be bool but found {t}. Use a comparison such as x > 0.", n.tok)
    def st(n):
        k = n.k
        if k == 'Decl':
            t = ex(n.c[0]) if n.c else None; top = sc[-1]
            if n.name in top:
                E('E200', f"'{n.name}' is already declared in this scope (line {top[n.name]['line']})", n.tok); return
            cnt[n.name] = cnt.get(n.name, 0) + 1; c = cnt[n.name]
            s = dict(name=n.name, type=n.ty0, scope=len(sc) - 1, line=n.tok.line, initialized=bool(n.c),
                     uid=n.name if c == 1 else f"{n.name}_{c}")
            rows.append(s); top[n.name] = s; n.sym = s
            if t: cmp(n, s, t)
        elif k == 'Assign':
            t = ex(n.c[0]); s = lk(n.name)
            if not s:
                E('E201', f"'{n.name}' is not declared. Declare it before assigning.", n.tok); return
            n.sym = s; cmp(n, s, t); s['initialized'] = True
        elif k == 'Print': ex(n.c[0])
        elif k == 'If': cond(n.c[0]); [st(x) for x in n.c[1:]]
        elif k == 'While': cond(n.c[0]); st(n.c[1])
        elif k == 'Block': sc.append({}); [st(x) for x in n.c]; sc.pop()
        else: [st(x) for x in n.c]
    st(ast)
    return rows, D
