import pytest
from fastapi.testclient import TestClient
from compiler.lexer import lex
from compiler.grammar import analyze
from compiler.pipeline import compile_source
from compiler.examples import EXAMPLES
from api.main import app
client = TestClient(app)
TEXTBOOK = "E -> T E1\nE1 -> + T E1 | e\nT -> F T1\nT1 -> * F T1 | e\nF -> ( E ) | id"

def codes(r): return [d['code'] for d in r['diagnostics']]

def test_lexer_positions():
    t, d = lex("int x = 5;\nprint(x);")
    p = next(x for x in t if x.lex == 'print')
    assert (p.line, p.col) == (2, 1) and not d

def test_lexer_invalid_char_and_malformed_number():
    assert lex("int x = @;")[1][0]['column'] == 9
    assert 'E102' in [d['code'] for d in lex("float y = 2.5.1;")[1]]

def test_first_follow_textbook():
    g = analyze(TEXTBOOK)
    assert g['first']['E'] == ['(', 'id'] and g['follow']['E'] == ['$', ')']
    assert g['follow']['F'] == ['$', ')', '*', '+'] and g['ll1']

def test_left_recursion_not_ll1():
    g = analyze("E -> E + T | T\nT -> id")
    assert g['left_recursion'] == ['E'] and not g['ll1'] and g['conflicts']

def test_ivlang_grammar_is_ll1():
    g = analyze(); assert g['ll1'] and g['conflicts'] == []

def test_syntax_error_location():
    r = compile_source("int x = 5\nprint(x);")
    d = r['diagnostics'][0]
    assert r['status'] == 'error' and d['code'] == 'E110' and (d['line'], d['column']) == (2, 1) and "';'" in d['message']

def test_semantic_errors_block_codegen():
    r = compile_source("int score = 90;\nprint(result);")
    assert 'E201' in codes(r) and 'assembly' not in r and r['diagnostics'][0]['line'] == 2
    assert 'E204' in codes(compile_source("int n = 5;\nbool f = n;"))
    assert 'E200' in codes(compile_source("int a = 1;\nint a = 2;"))

def test_tac_and_optimization():
    r = compile_source("int x = 2 + 3;\nprint(x);")
    assert r['tac'] == ['t1 = 2 + 3', 'x = t1', 'print x'] and r['optimized_tac'] == ['print 5']
    assert r['output'] == r['optimized_output'] == ['5']

def test_pass_negative_cases():
    r = compile_source("int a = 1 / 0;\nprint(a);")
    assert 't1 = 1 / 0' in r['optimized_tac'] and r['equivalent']
    src = "int a = 1;\nint b = 2;\nint c = a + b;\na = 5;\nint d = a + b;\nprint(c);\nprint(d);"
    assert 't2 = a + b' in compile_source(src, {'optimizations': ['cse']})['optimized_tac']
    assert 't2 = t1' in compile_source("int a = 1;\nint b = 2;\nint c = a + b;\nint d = a + b;\nprint(c);", {'optimizations': ['cse']})['optimized_tac']

@pytest.mark.parametrize('ex', EXAMPLES, ids=lambda e: e['id'])
def test_examples(ex):
    r = compile_source(ex['source'])
    assert (r['status'] == 'ok') == ex['valid']
    if ex['valid']: assert r['equivalent'] and r['assembly'][-1] == 'HALT'
    else: assert r['diagnostics'] and all(d['phase'] and d['code'] for d in r['diagnostics'])

def test_api_flow_and_limits():
    assert len(client.get('/api/v1/examples').json()) == 10
    r = client.post('/api/v1/compile', json={'source': EXAMPLES[0]['source']}).json()
    assert r['status'] == 'ok' and client.get(f"/api/v1/runs/{r['run_id']}").json()['run_id'] == r['run_id']
    big = client.post('/api/v1/compile', json={'source': 'int a = 1;\n' * 600}).json()
    assert big['diagnostics'][0]['code'] == 'E900'
    assert client.get('/api/v1/runs/nope').status_code == 404
    assert client.post('/api/v1/grammar/analyze', json={'productions': TEXTBOOK}).json()['ll1']

def test_ui_served_at_root():
    r = client.get('/')
    assert r.status_code == 200 and 'IntelliVision' in r.text
    assert client.get('/api/v1/examples').status_code == 200
