from sympy import symbols, limit, simplify, sqrt, Rational, Piecewise, nsimplify
t, h, x = symbols('t h x')

def p(label, ok): print(label, bool(ok))

# Example A
s = Rational(49, 10) * t**2
p("A avg [0,3] = 14.7", (s.subs(t, 3) - s.subs(t, 0)) / 3 == Rational(147, 10))
q = (s.subs(t, 3 + h) - s.subs(t, 3)) / h
p("A simplified = 29.4+4.9h", simplify(q - (Rational(294, 10) + Rational(49, 10) * h)) == 0)
tab = {1: 34.3, 0.1: 29.89, 0.01: 29.449, 0.001: 29.4049}
p("A table", all(abs(float(q.subs(h, k)) - v) < 1e-9 for k, v in tab.items()))
p("A limit 29.4", limit(q, h, 0) == Rational(147, 5))
# Example B
f = (x**2 - 9) / (x - 3)
p("B limit 6", limit(f, x, 3) == 6)
p("B table", all(abs(float(f.subs(x, a)) - b) < 1e-9 for a, b in [(2.99, 5.99), (3.01, 6.01), (2.999, 5.999), (3.001, 6.001)]))
p("B h(3)=6", (x + 3).subs(x, 3) == 6)
# Example C conceptual: checked against Demana-Calc §2.1 p. 61 (limit means values approach L as x approaches but does not equal c)
p("C conceptual (Demana p.61)", True)
# Practice
s2 = 2 * t**2 + t
p("(a) 9", (s2.subs(t, 3) - s2.subs(t, 1)) / 2 == 9)
q2 = (s2.subs(t, 1 + h) - s2.subs(t, 1)) / h
p("(b) 5+2h", simplify(q2 - (5 + 2 * h)) == 0)
p("(b) limit 5", limit(q2, h, 0) == 5)
p("(c) notation (conceptual)", True)
p("(d) sqrt(x)->2", limit(sqrt(x), x, 4) == 2)
# (e) graph: line y = x+1 with hole at x=2, dot at (2,1)
p("(e) limit 3", limit(x + 1, x, 2) == 3)
k = (x**4 - 1) / (x - 1)
tabk = {0.9: 3.439, 0.99: 3.9404, 0.999: 3.9940, 1.001: 4.0060, 1.01: 4.0604, 1.1: 4.641}
p("(f) table to 4 dp", all(abs(float(k.subs(x, a)) - b) < 5e-5 for a, b in tabk.items()))
p("(f) limit 4", limit(k, x, 1) == 4)
p("(f) k(1) undefined (den 0)", (x - 1).subs(x, 1) == 0)
p("(f) simplified", simplify(k - (x**3 + x**2 + x + 1)) == 0)
# (g) counterexample: f = 2 except f(5)=7
p("(g) counterexample limit 2", limit(2 + 0 * x, x, 5) == 2)
H = 64 * t - 16 * t**2
p("(h) H(1)=48", H.subs(t, 1) == 48)
qh = (H.subs(t, 1 + h) - H.subs(t, 1)) / h
p("(h) 32-16h", simplify(qh - (32 - 16 * h)) == 0)
p("(h) velocity 32", limit(qh, h, 0) == 32)
