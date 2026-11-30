GRAMMAR = """Program -> StmtList
StmtList -> Stmt StmtList | e
Stmt -> Type id DeclTail ; | id = Expr ; | print ( Expr ) ; | if ( Expr ) Block ElsePart | while ( Expr ) Block | Block
Type -> int | float | bool
DeclTail -> = Expr | e
ElsePart -> else Block | e
Block -> { StmtList }
Expr -> AndE OrT
OrT -> || AndE OrT | e
AndE -> EqE AndT
AndT -> && EqE AndT | e
EqE -> RelE EqT
EqT -> EqOp RelE EqT | e
EqOp -> == | !=
RelE -> AddE RelT
RelT -> RelOp AddE RelT | e
RelOp -> < | > | <= | >=
AddE -> MulE AddT
AddT -> AddOp MulE AddT | e
AddOp -> + | -
MulE -> Un MulT
MulT -> MulOp Un MulT | e
MulOp -> * | / | %
Un -> ! Un | - Un | Prim
Prim -> intlit | floatlit | true | false | id | ( Expr )"""

def analyze(text=GRAMMAR):
    P, N = [], []
    for l in text.splitlines():
        if '->' not in l:
            continue
        a, b = l.split('->')
        A = a.strip()
        if A not in N:
            N.append(A)
        cur = []
        for s in b.split():
            if s == '|':
                P.append((A, cur)); cur = []
            elif s != 'e':
                cur.append(s)
        P.append((A, cur))
    isn = N.__contains__
    nul = {n: False for n in N}; F = {n: set() for n in N}; Fo = {n: set() for n in N}
    ch = True
    while ch:
        ch = False
        for A, r in P:
            if not nul[A] and all(isn(s) and nul[s] for s in r):
                nul[A] = ch = True
    def fs(seq):
        o, n = set(), True
        for s in seq:
            o |= (F[s] if isn(s) else {s})
            if not (isn(s) and nul[s]):
                n = False; break
        return o, n
    ch = True
    while ch:
        ch = False
        for A, r in P:
            o, _ = fs(r)
            if not o <= F[A]:
                F[A] |= o; ch = True
    if N:
        Fo[N[0]].add('$')
    ch = True
    while ch:
        ch = False
        for A, r in P:
            for i, s in enumerate(r):
                if not isn(s):
                    continue
                o, n = fs(r[i + 1:])
                if n:
                    o = o | Fo[A]
                if not o <= Fo[s]:
                    Fo[s] |= o; ch = True
    T = {}
    for i, (A, r) in enumerate(P):
        o, n = fs(r)
        for t in (o | Fo[A] if n else o):
            T.setdefault((A, t), []).append(i)
    conf = [(k, v) for k, v in T.items() if len(v) > 1]
    E = {n: set() for n in N}
    for A, r in P:
        for s in r:
            if isn(s):
                E[A].add(s)
            if not (isn(s) and nul[s]):
                break
    lr = []
    for n in N:
        seen, st = set(), list(E[n])
        while st:
            x = st.pop()
            if x == n:
                lr.append(n); break
            if x not in seen:
                seen.add(x); st += list(E.get(x, ()))
    prod = lambda i: f"{P[i][0]} -> {' '.join(P[i][1]) or 'e'}"
    return dict(nonterminals=N, nullable=sorted(n for n in N if nul[n]),
                first={n: sorted(F[n]) for n in N}, follow={n: sorted(Fo[n]) for n in N},
                left_recursion=lr, cells=len(T), ll1=not conf and not lr,
                conflicts=[dict(nonterminal=k[0], lookahead=k[1], productions=[prod(i) for i in v]) for k, v in conf])
