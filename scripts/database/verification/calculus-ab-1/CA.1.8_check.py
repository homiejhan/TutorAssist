from sympy import symbols, limit, sqrt, log, tan, pi, Rational, floor, solve, S, cos
import math
x, t = symbols('x t', real=True)
def p(label, ok): print(label, bool(ok))

top, bot = x**2 - 4*x + 7, 2*x - 2
p("A f(3)=4", top.subs(x, 3) == 4)
p("A limits 4", limit(top, x, 3, '-') == 4 and limit(bot, x, 3, '+') == 4)
p("A samples", abs(2.99**2 - 4*2.99 + 7 - 3.9801) < 1e-9 and abs(2*3.01 - 2 - 4.02) < 1e-9)
f = sqrt(9 - x**2)
p("B endpoints", limit(f, x, -3, '+') == 0 and f.subs(x, -3) == 0 and limit(f, x, 3, '-') == 0 and f.subs(x, 3) == 0)
p("B interior positive", all(9 - c**2 > 0 for c in [-2.99, -1, 0, 1.5, 2.99]))
h = sqrt(x - 1)/(x**2 - 5*x + 6)
p("C denominator zeros 2, 3", set(solve(x**2 - 5*x + 6, x)) == {2, 3})
p("C h(1)=0", h.subs(x, 1) == 0)
p("C h(1.01)~0.051", abs(float(h.subs(x, 1.01)) - 0.051) < 5e-4 and abs(float((x**2 - 5*x + 6).subs(x, 1.01)) - 1.9701) < 1e-9)
# Practice
p("(a) 5,5,5", (2**2 + 1) == 5 and limit(3*x - 1, x, 2, '-') == 5 and limit(x**2 + 1, x, 2, '+') == 5)
p("(b) limit 1 != 3", limit(x**2, x, 1, '-') == 1 and limit(2 - x, x, 1, '+') == 1)
g = sqrt(4 - x)
p("(c) endpoint", limit(g, x, 4, '-') == 0 and g.subs(x, 4) == 0)
p("(d) zeros +-3", set(solve(x**2 - 9, x)) == {3, -3})
q = log(x - 2) + sqrt(6 - x)
p("(e) left limit at 6 = q(6) = ln 4", limit(q, x, 6, '-') == log(4) and q.subs(x, 6) == log(4))
p("(f) cos(pi/2) = 0 inside [0, pi]", cos(pi/2) == 0 and 0 < float(pi/2) < float(pi))
p("(g) int x", floor(2) == 2 and all(floor(2 + 10**-k) == 2 for k in range(1, 8)) and all(floor(2 - 10**-k) == 1 for k in range(1, 8)) and floor(3) == 3 and all(floor(3 - 10**-k) == 2 for k in range(1, 8)))
d1, d2 = 3*t, 30 + Rational(5, 2)*(t - 10)
p("(h) 30, 30, 30", d1.subs(t, 10) == 30 and limit(d1, t, 10, '-') == 30 and limit(d2, t, 10, '+') == 30)
