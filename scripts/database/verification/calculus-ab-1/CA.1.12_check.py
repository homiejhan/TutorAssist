from sympy import symbols, nsolve, cos, pi, Rational, solve, limit, S
import math
x = symbols('x', real=True)
def p(label, ok): print(label, bool(ok))

f = lambda v: v**3 + v - 3
p("A f(1)=-1, f(2)=7", f(1) == -1 and f(2) == 7)
p("A narrowing values", abs(f(1.2) + 0.072) < 1e-9 and abs(f(1.3) - 0.497) < 1e-9 and abs(f(1.21) + 0.018439) < 1e-9 and abs(f(1.22) - 0.035848) < 1e-9)
r = float(nsolve(x**3 + x - 3, x, 1.2))
p("A actual root in (1.21, 1.22)", 1.21 < r < 1.22)
# Example B: count sign changes of f - N between consecutive table values
def least(vals, N):
    return sum(1 for a, b in zip(vals, vals[1:]) if (a - N) * (b - N) < 0)
p("B N=1 at least 2", least([4, -1, 3, 6], 1) == 2)
p("B N=5 at least 1", least([4, -1, 3, 6], 5) == 1)
p("C f(1)=-1, f(3)=1, no zero", 1/(1 - 2) == -1 and 1/(3 - 2) == 1 and solve(1/(x - 2), x) == [])
# Practice
g = lambda v: v**3 - 4*v + 1
p("(a) 1, -2", g(0) == 1 and g(1) == -2)
p("(b) cos 0 - 0 = 1 > 0, cos(pi/2) - pi/2 < 0", math.cos(0) - 0 == 1 and math.cos(math.pi/2) - math.pi/2 < 0)
h = lambda v: v**3 + 2*v - 5
p("(c) values", h(1) == -2 and h(2) == 7 and abs(h(1.3) + 0.203) < 1e-9 and abs(h(1.4) - 0.544) < 1e-9)
r = float(nsolve(x**3 + 2*x - 5, x, 1.3))
p("(c) root in [1.3, 1.4]", 1.3 < r < 1.4)
p("(d) at least 3 zeros", least([5, -2, 1, 4, -1], 0) == 3)
p("(e) f(-1)=-1, f(2)=2, zero only at -2", (-1 + 2)/(-1) == -1 and (2 + 2)/2 == 2 and solve((x + 2)/x, x) == [-2])
p("(f) jump at 1 and 1.5 skipped", limit(x**2, x, 1, '-') == 1 and 2*1 == 2 and all(v**2 < 1 for v in [0, 0.5, 0.999]) and all(2*v >= 2 for v in [1, 2, 3]))
p("(g) at least 3 times", least([55, 61, 58, 52, 60], 57) == 3)
# (h) conceptual: D(6) = -L < 0 and D(14) = L > 0 for any trail length L > 0 (checked against Demana Theorem 8 statement)
L = 5.0
p("(h) sign change of D", (0 - L) < 0 < (L - 0))
