"""A2.1.5 check — y = a f(b(x-h)) + k. Order of operations checked against Stewart-PC §2.6
p.206 (shift last) and Blakely-ACA §9.4 Example 3 (stretch/reflect first)."""
import sympy as sp
from fractions import Fraction as F
x, a = sp.symbols('x a', real=True)
res = []
# Example A
yA = -2 * (x + 1)**2 + 3
res.append(("ExA pts", yA.subs(x, -1) == 3 and yA.subs(x, 0) == 1 and yA.subs(x, 1) == -5 and yA.subs(x, -2) == 1 and yA.subs(x, -3) == -5))
res.append(("ExA range", sp.maximum(yA, x) == 3))
# Example B
yB = sp.sqrt(2 * x - 6) + 1
res.append(("ExB", sp.expand(2 * (x - 3)) == 2 * x - 6 and yB.subs(x, 3) == 1 and yB.subs(x, 5) == 3 and sp.solve_univariate_inequality(2 * x - 6 >= 0, x, relational=False) == sp.Interval(3, sp.oo)))
# Example C
res.append(("ExC", sp.solve(sp.Eq(a * abs(4 - 2) - 1, 5), a) == [3] and 3 * abs(0 - 2) - 1 == 5))
# Example D: f tent; g(x) = -f(2(x-1)) + 3
f = lambda t: (t + 2) if -2 <= t <= 0 else (2 - t) if 0 < t <= 2 else None
g = lambda t: -f(2 * (t - 1)) + 3
res.append(("ExD pts", g(0) == 3 and g(1) == 1 and g(2) == 3))
res.append(("ExD pieces", all(g(t) == 3 - 2 * t for t in [F(k, 4) for k in range(0, 5)]) and all(g(t) == 2 * t - 1 for t in [F(k, 4) for k in range(4, 9)])))
# Practice
res.append(("(a)", F(1, 2) * (6 - 4)**3 + 2 == 6))
yb = -abs(x + 3) - 5
res.append(("(b)", yb.subs(x, -3) == -5 and sp.maximum(yb, x) == -5))
res.append(("(c)", sp.expand((2 * x + 10)**2 - (2 * (x + 5))**2) == 0 and sp.expand((2 * x + 10)**2 - 4 * (x + 5)**2) == 0 and sp.solve((2 * x + 10)**2, x) == [-5]))
res.append(("(d)", sp.solve(sp.Eq(a * (-1 + 3)**2 + 4, -4), a) == [-2] and (-2 * (x + 3)**2 + 4).subs(x, -1) == -4))
res.append(("(e)", sp.solve(sp.Eq(a * sp.cbrt(9 - 1) - 2, 2), a) == [2] and 2 * sp.cbrt(9 - 1) - 2 == 2))
yf = -sp.sqrt(x + 1) + 2
res.append(("(f)", sp.solve(sp.Eq(a * sp.sqrt(3 + 1) + 2, 0), a) == [-1] and yf.subs(x, 3) == 0 and yf.subs(x, 8) == -1 and yf.subs(x, -1) == 2))
ff = lambda t: 2 * t if 0 <= t <= 2 else (8 - 2 * t) if 2 < t <= 4 else None
gg = lambda t: -F(1, 2) * ff(t + 2) + 1
res.append(("(g)", gg(-2) == 1 and gg(0) == -1 and gg(2) == 1 and min(gg(F(k, 4)) for k in range(-8, 9)) == -1 and max(gg(F(k, 4)) for k in range(-8, 9)) == 1))
P = -sp.Rational(1, 2) * (x - 40)**2 + 200
res.append(("(h)", sp.maximum(P, x) == 200 and P.subs(x, 40) == 200 and P.subs(x, 30) == 150))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
