import copy
from .runtime import isc, ev

def W(q): return q['op'] not in ('label', 'goto', 'iffalse', 'print')

def constprop(c):
    env, k = {}, 0
    for q in c:
        if q['op'] == 'label': env = {}; continue
        for a in ('a1', 'a2'):
            if q[a] is not None and q[a] in env: q[a] = env[q[a]]; k += 1
        if W(q):
            if q['op'] == '=' and isc(q['a1']): env[q['res']] = q['a1']
            else: env.pop(q['res'], None)
        if q['op'] in ('goto', 'iffalse'): env = {}
    return c, k

def fold(c):
    o, k = [], 0
    for q in c:
        if W(q) and q['op'] != '=' and isc(q['a1']) and (q['a2'] is None or isc(q['a2'])):
            v = ev(q['op'], q['a1'], q['a2'])
            if v is not None:
                o.append(dict(op='=', a1=v, a2=None, res=q['res'], line=q['line'])); k += 1; continue
        if q['op'] == 'iffalse' and isc(q['a1']):
            k += 1
            if q['a1'] == 'false': o.append(dict(op='goto', a1=None, a2=None, res=q['res'], line=q['line']))
            continue
        o.append(q)
    return o, k

def cse(c):
    av, k = [], 0
    for q in c:
        if q['op'] in ('label', 'goto', 'iffalse'): av = []; continue
        if not W(q): continue
        ex = q['op'] not in ('=', 'tof')
        if ex:
            h = next((e for e in av if e[:3] == (q['op'], q['a1'], q['a2'])), None)
            if h: q['op'] = '='; q['a1'] = h[3]; q['a2'] = None; k += 1
        av = [e for e in av if q['res'] not in (e[1], e[2], e[3])]
        if ex and q['op'] != '=' and q['res'] not in (q['a1'], q['a2']): av.append((q['op'], q['a1'], q['a2'], q['res']))
    return c, k

def dce(c):
    k = 0
    while True:
        u = {x for q in c for x in (q['a1'], q['a2']) if x is not None}
        n = [q for q in c if not (W(q) and (q['res'] not in u or (q['op'] == '=' and q['a1'] == q['res'])))]
        if len(n) == len(c): return c, k
        k += len(c) - len(n); c = n

PASSES = {
    'constprop': (constprop, 'A name holds a literal assigned earlier in the same basic block.'),
    'fold': (fold, 'All operands are literals; division by zero is never folded.'),
    'cse': (cse, 'Same operator and operands already computed in the block and not reassigned.'),
    'dce': (dce, 'The assigned name is never read; print is never removed.')}

def optimize(code, enabled=None):
    c, tot = copy.deepcopy(code), {}
    for _ in range(3):
        ch = False
        for pid, (fn, _p) in PASSES.items():
            if enabled is None or pid in enabled:
                c, k = fn(c)
                if k: ch = True; tot[pid] = tot.get(pid, 0) + k
        if not ch: break
    return c, [dict(name=i, changes=tot.get(i, 0), enabled=enabled is None or i in enabled, precondition=p[1]) for i, p in PASSES.items()]
