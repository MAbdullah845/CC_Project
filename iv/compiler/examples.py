E = lambda i, t, v, s: dict(id=i, title=t, valid=v, source=s)
EXAMPLES = [
 E('basic', 'Valid program', True, "int price = 10;\nint quantity = 3;\nint total = price * quantity;\nif (total > 20) {\n  print(total);\n} else {\n  print(0);\n}"),
 E('opt', 'Optimization demo', True, "int a = 2 + 3;\nint b = a * 4;\nint c = a * 4;\nint unused = 99;\nint i = 0;\nwhile (i < 3) {\n  print(i + b);\n  i = i + 1;\n}\nprint(c - b);"),
 E('scopes', 'Nested scopes', True, "int x = 1;\nif (x == 1) {\n  int x = 2;\n  print(x);\n}\nprint(x);"),
 E('float', 'Float math', True, "float r = 2.5;\nfloat area = 3.14 * r * r;\nprint(area);\nprint(7 / 2);"),
 E('bool', 'Boolean logic', True, "bool a = true;\nbool b = 3 > 2 && !false;\nif (a || b) { print(1); }"),
 E('loop', 'Countdown loop', True, "int i = 3;\nwhile (i > 0) {\n  print(i * 2);\n  i = i - 1;\n}"),
 E('sem', 'Semantic error', False, "int score = 90;\nprint(result);\nbool ok = score + 1;"),
 E('type', 'Type error', False, "int n = 5;\nbool f = n;\nint m = 2.5;\nif (n) { print(n); }"),
 E('syntax', 'Syntax error', False, "int x = 5\nprint(x);"),
 E('lex', 'Lexical error', False, "int x = 5 @ 3;\nfloat y = 2.5.1;")]
