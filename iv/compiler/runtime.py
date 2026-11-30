import re
def isc(s): return s is not None and re.fullmatch(r'-?\d+(\.\d+)?|true|false', s) is not None
def pv(s): return (s == 'true') if s in ('true', 'false') else float(s) if '.' in s else int(s)

def ev(op, a, b=None):
    f = '.' in (a + (b or '')); x = pv(a); y = 0 if b is None else pv(b)
    if op == 'tof': return f"{float(x):.1f}"
    if op in ('/', '%') and y == 0: return None
    r = {'+': lambda: x + y, '-': lambda: x - y, '*': lambda: x * y, '/': lambda: x / y if f else int(x / y),
         '%': lambda: x - y * int(x / y), '<': lambda: x < y, '>': lambda: x > y, '<=': lambda: x <= y,
         '>=': lambda: x >= y, '==': lambda: x == y, '!=': lambda: x != y, '&&': lambda: x and y,
         '||': lambda: x or y, 'neg': lambda: -x, 'not': lambda: not x}[op]()
    if isinstance(r, bool): return 'true' if r else 'false'
    if f: return f"{r:.1f}" if float(r).is_integer() else repr(float(r))
    return str(int(r))

def execute(code, limit=20000):
    L = {q['res']: i for i, q in enumerate(code) if q['op'] == 'label'}
    env, out, pc, n = {}, [], 0, 0
    v = lambda s: s if isc(s) else env.get(s, '0')
    while pc < len(code):
        n += 1
        if n > limit: out.append('[stopped: step limit]'); break
        q = code[pc]; pc += 1; op = q['op']
        if op == 'goto': pc = L[q['res']]
        elif op == 'iffalse':
            if v(q['a1']) == 'false': pc = L[q['res']]
        elif op == 'print': out.append(v(q['a1']))
        elif op == '=': env[q['res']] = v(q['a1'])
        elif op != 'label':
            r = ev(op, v(q['a1']), None if q['a2'] is None else v(q['a2']))
            if r is None: out.append('[runtime error: division by zero]'); break
            env[q['res']] = r
    return out
