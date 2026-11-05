"""A2.1.2 check — parent functions, domain/range, intercepts, increasing/decreasing.
Parent-table facts re-derived numerically; piecewise graphs recomputed from their rules.
Conceptual items checked against Foerster-AT §2-4 (function definition), Blakely-ACA §9.3
(domain rule), Stewart-PC §2.3 p.176 (increasing/decreasing definition)."""
import sympy as sp
from fractions import Fraction as F
x = sp.symbols('x', real=True)
res = []

def increasing(f, a, b, n=200):
    pts = [a + (b - a) * i / n for i in range(n + 1)]
    return all(f(pts[i]) < f(pts[i + 1]) for i in range(n))
def decreasing(f, a, b, n=200):
    pts = [a + (b - a) * i / n for i in range(n + 1)]
    return all(f(pts[i]) > f(pts[i + 1]) for i in range(n))
cbrt = lambda t: sp.sign(t) * abs(t) ** sp.Rational(1, 3)

# Parent table
res.append(("table x", increasing(lambda t: t, -10, 10)))
res.append(("table x^2", decreasing(lambda t: t**2, -10, 0) and increasing(lambda t: t**2, 0, 10) and min(t**2 for t in range(-10, 11)) == 0))
res.append(("table x^3", increasing(lambda t: t**3, -10, 10)))
res.append(("table |x|", decreasing(abs, -10, 0) and increasing(abs, 0, 10)))
res.append(("table sqrt", increasing(lambda t: sp.sqrt(t), 0, 10) and sp.sqrt(sp.Integer(-1)).is_real is False))
res.append(("table cbrt", increasing(cbrt, -10, 10) and cbrt(-8) == -2))
res.append(("table 1/x", decreasing(lambda t: 1 / t, -10, -F(1, 10)) and decreasing(lambda t: 1 / t, F(1, 10), 10) and sp.solve(sp.Eq(1 / x, 0), x) == []))
res.append(("gold box 1/x", F(1, -1) < F(1, 1)))
# Example A
gA = lambda t: (-t - 2) if t <= -1 else (-1 + F(4, 3) * (t + 1)) if t <= 2 else F(3)
res.append(("ExA domain/range", min(gA(F(k, 10)) for k in range(-40, 51)) == -1 and max(gA(F(k, 10)) for k in range(-40, 51)) == 3))
res.append(("ExA x-ints", sp.solve(sp.Eq(-x - 2, 0), x) == [-2] and sp.solve(sp.Eq(-1 + sp.Rational(4, 3) * (x + 1), 0), x) == [sp.Rational(-1, 4)]))
res.append(("ExA y-int", gA(0) == F(1, 3)))
res.append(("ExA inc/dec", decreasing(gA, -4, -1) and increasing(gA, -1, 2) and gA(F(5, 2)) == gA(4) == 3))
res.append(("ExA joins", gA(-1) == -1 and -1 + F(4, 3) * 3 == 3))
# Example B
res.append(("ExB p", sp.solve_univariate_inequality(2 * x - 6 >= 0, x, relational=False) == sp.Interval(3, sp.oo)))
res.append(("ExB q", set(sp.solve(x**2 - 9, x)) == {-3, 3}))
res.append(("ExB r", sp.solve_univariate_inequality(x + 1 >= 0, x, relational=False) == sp.Interval(-1, sp.oo) and sp.solve(x - 2, x) == [2]))
# Example C
res.append(("ExC", (-2)**3 == -8 and cbrt(-8) == -2 and (-3)**2 == 9 == 3**2 and abs(-3) == abs(3)))
# Practice
res.append(("(a)", increasing(lambda t: t**3, -2, 1) and (-2)**3 == -8 and 1**3 == 1 and sp.solve(x**3, x) == [0]
            and sp.calculus.util.function_range(x**3, x, sp.Interval(-2, 1)) == sp.Interval(-8, 1)))
res.append(("(b)", sp.solve(sp.Eq(1 / x**2, 0), x) == [] and sp.solve(x**2, x) == [0]
            and sp.calculus.util.function_range(1 / x**2, x, sp.S.Reals) == sp.Interval.open(0, sp.oo)
            and sp.limit(1 / x**2, x, 0) == sp.oo and sp.limit(1 / x**2, x, sp.oo) == 0 and (1 / x**2).subs(x, 1 / sp.sqrt(5)) == 5))
res.append(("(c)", sp.solve_univariate_inequality(5 - x >= 0, x, relational=False) == sp.Interval(-sp.oo, 5)))
res.append(("(d)", set(sp.solve(x**2 - 4 * x, x)) == {0, 4}))
kE = lambda t: (3 - t) if t <= 1 else (2 + F(3, 2) * (t - 1)) if t <= 3 else (5 - 2 * (t - 3))
vals = [kE(F(k, 10)) for k in range(-30, 41)]
res.append(("(e) range", min(vals) == 2 and max(vals) == 6 and kE(-3) == 6 and kE(1) == 2 and kE(3) == 5 and kE(4) == 3))
res.append(("(e) joins", 3 - 1 == 2 and 2 + F(3, 2) * 2 == 5))
res.append(("(e) ints", kE(0) == 3 and min(vals) > 0))
res.append(("(e) inc/dec", decreasing(kE, -3, 1) and increasing(kE, 1, 3) and decreasing(kE, 3, 4)))
fu = sp.calculus.util
parents = {"x": x, "x^2": x**2, "x^3": x**3, "|x|": sp.Abs(x), "sqrt": sp.sqrt(x), "1/x": 1 / x}
dom = {k: fu.continuous_domain(f, x, sp.S.Reals) for k, f in parents.items()}
rng = {k: fu.function_range(f, x, dom[k]) for k, f in parents.items()}
# cube root: defined for every real (real_root(-8, 3) = -2) and onto (cbrt(t^3) = t), so domain = range = all reals
parents["cbrt"] = sp.real_root(x, 3); dom["cbrt"] = rng["cbrt"] = sp.S.Reals
assert sp.real_root(-8, 3) == -2 and all(sp.real_root(sp.Integer(k)**3, 3) == k for k in range(-5, 6))
same = {k for k in parents if dom[k] == rng[k]}
decr = {k for k, f in parents.items() if any(sp.N(f.subs(x, a)) > sp.N(f.subs(x, b)) for a, b in [(-3, -2), (2, 3), (-2, -1), (1, 2)] if a in dom[k] and b in dom[k])}
res.append(("(f)", same == {"x", "x^3", "sqrt", "cbrt", "1/x"} and decr == {"x^2", "|x|", "1/x"}))
res.append(("(g)", len({1, 2, 3}) == 3 and sp.solve(sp.Eq(4, x**2), x) == [-2, 2]))
hE = lambda t: (2 + 2 * t) if t <= 2 else F(6) if t <= 3 else (6 - F(3, 2) * (t - 3)) if t <= 5 else (3 + 2 * (t - 5))
hv = [hE(F(k, 10)) for k in range(0, 61)]
res.append(("(h)", min(hv) == 2 and max(hv) == 6 and hE(0) == 2 and hE(2) == 6 and hE(5) == 3 and hE(6) == 5
            and increasing(hE, 0, 2) and increasing(hE, 5, 6) and decreasing(hE, 3, 5) and hE(F(5, 2)) == 6))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
