from sympy import symbols, limit, log, tan, csc, pi, Rational, oo, sin, cos
import math
x, pp = symbols('x p', real=True)
def p(label, ok): print(label, bool(ok))

A = (3 - x)/(x + 1)**2
p("A both sides +oo", limit(A, x, -1, '-') == oo and limit(A, x, -1, '+') == oo)
p("A samples 410, 390", abs(float(A.subs(x, -1.1)) - 410) < 1e-6 and abs(float(A.subs(x, -0.9)) - 390) < 1e-6)
g = (x - 4)/((x - 2)*(x + 1))
p("B -1-: -oo, -1+: +oo", limit(g, x, -1, '-') == -oo and limit(g, x, -1, '+') == oo)
p("B 2-: +oo, 2+: -oo", limit(g, x, 2, '-') == oo and limit(g, x, 2, '+') == -oo)
p("B numerators -2, -5", (x - 4).subs(x, 2) == -2 and (x - 4).subs(x, -1) == -5)
p("B samples", abs(float(g.subs(x, 1.99)) - 67.2) < 0.05 and abs(float(g.subs(x, 2.01)) + 66.1) < 0.05)
p("C ln(x-3) -> -oo", limit(log(x - 3), x, 3, '+') == -oo)
p("C tan at pi/2", limit(tan(x), x, pi/2, '-') == oo and limit(tan(x), x, pi/2, '+') == -oo)
p("C tan at -pi/2", limit(tan(x), x, -pi/2, '-') == oo and limit(tan(x), x, -pi/2, '+') == -oo)
p("C samples", abs(math.tan(1.57) - 1256) < 1 and abs(math.tan(1.58) + 108.6) < 0.1)
# Practice
p("(a) +oo, -oo", limit(2/(x - 5), x, 5, '+') == oo and limit(2/(x - 5), x, 5, '-') == -oo)
p("(b) +oo", limit(x**2/(x + 3)**2, x, -3) == oo)
p("(c) -oo", limit((x + 2)/(x**2 - 1), x, 1, '-') == -oo)
f = (x**2 - 4)/(x**2 + x - 6)
p("(d) hole at 2 (4/5)", limit(f, x, 2) == Rational(4, 5))
p("(d) -3-: +oo, -3+: -oo", limit(f, x, -3, '-') == oo and limit(f, x, -3, '+') == -oo)
p("(e) csc at pi", limit(1/sin(x), x, pi, '-') == oo and limit(1/sin(x), x, pi, '+') == -oo)
p("(f) -oo", limit(log(x - 2), x, 2, '+') == -oo)
p("(g) counterexample limit 2", limit((x**2 - 1)/(x - 1), x, 1) == 2)
C = 40*pp/(100 - pp)
p("(h) +oo", limit(C, pp, 100, '-') == oo)
