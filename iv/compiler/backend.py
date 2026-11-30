from .runtime import isc
AO = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD', '<': 'LT', '>': 'GT', '<=': 'LE', '>=': 'GE',
      '==': 'EQ', '!=': 'NE', '&&': 'AND', '||': 'OR', 'neg': 'NEG', 'not': 'NOT', 'tof': 'ITOF'}

def asm(c):
    o = []
    def ld(r, s): o.append(f"LDI {r}, {s}" if isc(s) else f"LD  {r}, {s}")
    for i, q in enumerate(c):
        op = q['op']; o.append(f"; IR {i + 1}" + (f" (source line {q['line']})" if q['line'] else ''))
        if op == 'label': o.append(q['res'] + ':')
        elif op == 'goto': o.append('JMP ' + q['res'])
        elif op == 'iffalse': ld('R1', q['a1']); o.append('JZ  R1, ' + q['res'])
        elif op == 'print': ld('R1', q['a1']); o.append('OUT R1')
        elif op == '=': ld('R1', q['a1']); o.append(f"ST  {q['res']}, R1")
        else:
            ld('R1', q['a1'])
            if q['a2'] is not None: ld('R2', q['a2']); o.append(f"{AO[op]:<3} R1, R1, R2")
            else: o.append(f"{AO[op]:<3} R1, R1")
            o.append(f"ST  {q['res']}, R1")
    return o + ['HALT']
