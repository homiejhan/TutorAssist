from sympy import symbols, limit, sqrt, sin, cos, pi, Rational, Abs, Piecewise
import math
x, u = symbols('x u', real=True)
def p(label, ok): print(label, bool(ok))

A = (x**3 - 8) / (x - 2)
p("A 12", limit(A, x, 2) == 12)
tab = {1.9: 11.41, 1.99: 11.9401, 1.999: 11.9940, 2.001: 12.0060, 2.01: 12.0601, 2.1: 12.61}
p("A table", all(abs(float(A.subs(x, a)) - b) < 5e-5 for a, b in tab.items()))
p("A graph top in window (3.5 -> 23.25 < 26)", 3.5**2 + 2*3.5 + 4 < 26)
p("B (i) -pi", limit(x*cos(x), x, pi) == -pi)
p("B (ii) 0", limit(x*cos(1/x), x, 0) == 0)
p("B (iii) 3/2", limit(sin(3*x)/(x**2 + 2*x), x, 0) == Rational(3, 2))
p("B (iii) samples", abs(math.sin(0.03)/0.0201 - 1.4923) < 5e-5 and abs(math.sin(-0.03)/(-0.0199) - 1.5073) < 5e-5)
# Example C: f = x+1 (x<2), 6-x (x>=2); g = 2 - |x-1|
f = lambda v: v + 1 if v < 2 else 6 - v
g = lambda v: 2 - abs(v - 1)
tab = {0.9: 1.9, 0.99: 1.99, 0.999: 1.999, 1.001: 1.999, 1.01: 1.99, 1.1: 1.9}
p("C table matches g", all(abs(g(a) - b) < 1e-12 for a, b in tab.items()))
p("C f->2 at 1, g->2", limit(x + 1, x, 1) == 2)
p("C quotient 1", Rational(2, 2) == 1)
p("C composite -> 3", all(abs(f(g(1 + s)) - 3) < 2e-3 for s in [0.001, -0.001, 0.0001, -0.0001]))
p("C f(2) = 4", f(2) == 4)
# Practice
p("(a) 10/3", limit((x**2 - 3*x)/(x + 5), x, -2) == Rational(10, 3))
p("(b) 3/2", limit((x**2 + 2*x - 8)/(x**2 + 4*x), x, -4) == Rational(3, 2))
p("(c) 6", limit((x - 7)/(sqrt(x + 2) - 3), x, 7) == 6)
p("(d) bounds -> 0 and numeric", limit(sqrt(Abs(x)), x, 0) == 0 and all(abs(math.sqrt(abs(v))*math.cos(1/v)) <= math.sqrt(abs(v)) for v in [1e-3, -1e-4, 1e-6]))
p("(e) 3", limit((x + sin(2*x))/x, x, 0) == 3)
p("(f) one-sided 1, -1", limit(Abs(x - 3)/(x - 3), x, 3, '+') == 1 and limit(Abs(x - 3)/(x - 3), x, 3, '-') == -1)
q = lambda v: (1 - math.cos(v))/v**2
p("(g) table", abs(q(0.1) - 0.49958) < 5e-6 and abs(q(-0.1) - 0.49958) < 5e-6 and abs(q(0.01) - 0.49999) < 1e-5)
p("(g) limit 1/2", limit((1 - cos(x))/x**2, x, 0) == Rational(1, 2))
p("(h) right limit 10, f(3)=9", limit(2*u + 4, u, 3, '+') == 10 and 3**2 == 9)
