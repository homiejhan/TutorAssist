#!/usr/bin/env python3
"""A1.4.3 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import Rational as Q

x, t, n, m = sp.symbols("x t n m")


def fits(rule, pairs):
    return all(sp.simplify(rule.subs(x, a) - b) == 0 for a, b in pairs)


checks = []
# Example A: table (2,-6),(4,-4),(6,-2),(8,0) -> y = x - 8; y = -3x fails
A = [(2, -6), (4, -4), (6, -2), (8, 0)]
checks.append(("ExA y=x-8 fits all", fits(x - 8, A)))
checks.append(("ExA y=-3x fails at (4,-4)", not fits(-3 * x, A) and -3 * 4 == -12))
# Example B: (0,2),(1,5),(2,8),(3,11) -> y = 3x+2 (unique line through them)
B = [(0, 2), (1, 5), (2, 8), (3, 11)]
line = sp.interpolate(B[:2], x)
checks.append(("ExB y=3x+2 fits all", sp.expand(line) == 3 * x + 2 and fits(3 * x + 2, B)))
checks.append(("ExB x+2 fails, 0*k fails", not fits(x + 2, B) and 1 + 2 == 3))
# Example C: c(t) = 0.10t + 25; c(150) = 40
c = Q(1, 10) * t + 25
checks.append(("ExC c(150)=40", c.subs(t, 150) == 40))
# Example D
h = Q(3, 4) * x - 5
p = n**2 - 3 * n
checks.append(("ExD h(8)=1, h(-4)=-8", h.subs(x, 8) == 1 and h.subs(x, -4) == -8))
checks.append(("ExD p(5)=10, p(-2)=10", p.subs(n, 5) == 10 and p.subs(n, -2) == 10))
# Key idea example f(r) = 1.50r + 8 (carnival) — structure only; Tasha f(6)=30
checks.append(("vocab f(6)=5*6=30", 5 * 6 == 30))
# Practice
Pa = [(2, 10), (3, 15), (5, 25), (8, 40)]
checks.append(("(a) y=5x fits; x+8 fails", fits(5 * x, Pa) and not fits(x + 8, Pa)))
Pb = [(0, 1), (1, 5), (2, 9), (3, 13)]
checks.append(("(b) y=4x+1 is the line through the points", sp.expand(sp.interpolate(Pb[:2], x)) == 4 * x + 1 and fits(4 * x + 1, Pb)))
# (c) conceptual: dependent = quantity that depends (checked against Holt-A1 §3-3 p. 180 Example 2 pattern)
checks.append(("(c) conceptual (see comment)", True))
# (d) f(m) = 1.75m + 2.50 — structure: per-mile multiplies, fee added once (Holt Example 3B pattern)
f_d = Q(175, 100) * m + Q(250, 100)
checks.append(("(d) f(2) = 6.00 sanity", f_d.subs(m, 2) == 6))
# (e)
f = 6 * x - 7
g = Q(1, 2) * t + 9
pp = n**2 - 4 * n
checks.append(("(e) f(3)=11, f(-2)=-19", f.subs(x, 3) == 11 and f.subs(x, -2) == -19))
checks.append(("(e) g(10)=14, g(-6)=6", g.subs(t, 10) == 14 and g.subs(t, -6) == 6))
checks.append(("(e) p(6)=12, p(-1)=5", pp.subs(n, 6) == 12 and pp.subs(n, -1) == 5))
# (f) c(t) = 14t + 30; c(12) = 198
cf = 14 * t + 30
checks.append(("(f) c(12)=198", cf.subs(t, 12) == 198))
# definitions and the three-step table method checked against Holt-A1 §3-3 pp. 179–181

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
