from sympy import symbols, limit, Abs, cos, sin, pi, Rational, log, Piecewise, ceiling, oo, N
x = symbols('x', real=True)
def p(label, ok): print(label, bool(ok))

# Example A: f = x+2 on [-3,0), 4-x on [0,2), f(2)=1, x on (2,5]
p("A left 0 -> 2", limit(x + 2, x, 0, '-') == 2)
p("A right 0 -> 4 = f(0)", limit(4 - x, x, 0, '+') == 4 and (4 - 0) == 4)
p("A at 2 left 2", limit(4 - x, x, 2, '-') == 2)
p("A at 2 right 2", limit(x, x, 2, '+') == 2)
# Example B
g = (x**2 + x - 2) / Abs(x - 1)
p("B left -3", limit(g, x, 1, '-') == -3)
p("B right 3", limit(g, x, 1, '+') == 3)
tab = {0.9: -2.9, 0.99: -2.99, 0.999: -2.999, 1.001: 3.001, 1.01: 3.01, 1.1: 3.1}
p("B table", all(abs(float(g.subs(x, a)) - b) < 1e-9 for a, b in tab.items()))
# Example C
c = lambda v: cos(pi / v)
p("C 0.1,0.01,0.001 give 1", all(c(Rational(1, 10**k)) == 1 for k in (1, 2, 3)))
p("C 1/3,1/5,1/1001 give -1", all(c(Rational(1, n)) == -1 for n in (3, 5, 1001)))
p("C 2/3, 2/1001 give 0", c(Rational(2, 3)) == 0 and c(Rational(2, 1001)) == 0)
p("C 1/1000 vs 1/1001 differ < 1e-6", Rational(1, 1000) - Rational(1, 1001) < Rational(1, 10**6))
# Practice graph h: -x on [-3,-1), x+2 on (-1,1], x-1 on (1,4]
p("(a) 1,1,1", limit(-x, x, -1, '-') == 1 and limit(x + 2, x, -1, '+') == 1)
p("(b) 3, 0, h(1)=3", limit(x + 2, x, 1, '-') == 3 and limit(x - 1, x, 1, '+') == 0 and (1 + 2) == 3)
p("(c) 2", limit(x - 1, x, 3) == 2)
e = (2**x - 1) / x
tab = {-0.1: 0.6697, -0.01: 0.6908, -0.001: 0.6929, 0.001: 0.6934, 0.01: 0.6956, 0.1: 0.7177}
p("(d) table 4dp", all(abs(float(e.subs(x, a)) - b) < 5e-5 for a, b in tab.items()))
p("(d) limit ln2 ~ 0.69", limit(e, x, 0) == log(2) and round(float(log(2)), 2) == 0.69)
r = 1 / (x - 2)**2
tab = {1.9: 100, 1.99: 10000, 1.999: 10**6, 2.001: 10**6, 2.01: 10000, 2.1: 100}
p("(e) table (r = 1/(x-2)^2)", all(abs(float(r.subs(x, a)) - b) / b < 1e-9 for a, b in tab.items()))
p("(e) unbounded", limit(r, x, 2) == oo)
q = lambda v: sin(2 * pi / v)
p("(f) 0, 1, -1", q(Rational(1, 10)) == 0 and q(Rational(4, 41)) == 1 and q(Rational(4, 43)) == -1)
p("(f) general patterns", all(q(Rational(1, n)) == 0 and q(Rational(4, 4*n + 1)) == 1 and q(Rational(4, 4*n + 3)) == -1 for n in range(1, 30)))
# (g) using Example A values
p("(g) (ii) only", (2 != 4) and (4 == 4) and (2 != 1))
C = lambda t: 3 * ceiling(t)
p("(h) left 6", all(C(2 - Rational(1, 10**k)) == 6 for k in range(1, 6)))
p("(h) right 9", all(C(2 + Rational(1, 10**k)) == 9 for k in range(1, 6)))
p("(h) C(2)=6, C(1.2)=6", C(2) == 6 and C(Rational(6, 5)) == 6)
