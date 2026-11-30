from .lexer import lex, diag
from .grammar import analyze as gan
from .parser import parse, ParseError
from .semantic import analyze as sem
from .ir import gen, fmt, quad
from .optimizer import optimize, PASSES
from .backend import asm
from .runtime import execute
MAX_CHARS, MAX_LINES = 5000, 500
IV = gan()

def compile_source(src, options=None):
    en = (options or {}).get('optimizations', list(PASSES))
    R = dict(status='error', diagnostics=[], phases={p: 'skip' for p in ('lex', 'grammar', 'parse', 'semantic', 'ir', 'optimize', 'asm')})
    D = R['diagnostics']
    if len(src) > MAX_CHARS or src.count('\n') + 1 > MAX_LINES:
        D.append(dict(phase='system', severity='error', code='E900', message=f'Input too large: limit is {MAX_CHARS} characters and {MAX_LINES} lines.', line=1, column=1, start=0, end=0))
        return R
    toks, ld = lex(src)
    R['tokens'] = [t.to_dict() for t in toks if t.type != '$']
    R['grammar'] = dict(ll1=IV['ll1'], conflicts=len(IV['conflicts']), recommended='recursive descent (LL(1))' if IV['ll1'] else None)
    R['phases']['grammar'] = 'ok' if IV['ll1'] else 'fail'
    if ld:
        D += ld; R['phases']['lex'] = 'fail'; return R
    R['phases']['lex'] = 'ok'
    try:
        ast = parse(toks)
    except ParseError as e:
        D.append(diag('syntax', 'error', 'E110', e.msg + '. Check the statement before this token.', e.tok))
        R['phases']['parse'] = 'fail'; return R
    R['phases']['parse'] = 'ok'; R['ast'] = ast.to_dict()
    rows, sd = sem(ast); D += sd; R['symbols'] = rows
    if any(d['severity'] == 'error' for d in sd):
        R['phases']['semantic'] = 'fail'; return R
    R['phases']['semantic'] = 'ok'
    code = gen(ast); R['tac'] = [fmt(q) for q in code]; R['quads'] = [quad(q) for q in code]; R['phases']['ir'] = 'ok'
    opt, ev = optimize(code, en); R['optimized_tac'] = [fmt(q) for q in opt]; R['optimization_events'] = ev; R['phases']['optimize'] = 'ok'
    R['assembly'] = asm(opt); R['phases']['asm'] = 'ok'
    o1, o2 = execute(code), execute(opt)
    R.update(output=o1, optimized_output=o2, equivalent=o1 == o2, status='ok')
    return R
