"""A2.4.10 — recompute every model value, difference table, fitted equation and regression claim."""
import numpy as np
from sympy import symbols, expand, solve, Rational, Poly, real_roots, diff, nsolve, N

x, t, a, b, c, d = symbols("x t a b c d")

def diffs(vals, n):
    v = list(vals)
    out = []
    for _ in range(n):
        v = [q - p for p, q in zip(v, v[1:])]
        out.append(v)
    return out

def fit_cubic(xs, ys):
    eqs = [a * xi**3 + b * xi**2 + c * xi + d - yi for xi, yi in zip(xs, ys)]
    return solve(eqs, [a, b, c, d])

def approx(u, v, tol):
    return abs(float(u) - float(v)) <= tol

VA = expand(x * (20 - 2 * x) * (16 - 2 * x))
VA_max_x = max(real_roots(Poly(diff(VA, x), x)), key=lambda r: VA.subs(x, r) if 0 < r < 8 else -1)
Va = expand(x * (30 - 2 * x) * (20 - 2 * x))
Vh = expand(x**2 * (12 - 2 * x))

# regression recomputed from the raw data with numpy (independent of the lesson's rounded coefficients)
tt = np.array([0, 4, 8, 12, 16, 20.]); TT = np.array([50, 46, 55, 70, 68, 58.])
coef = np.polyfit(tt, TT, 3); p = np.poly1d(coef)
crit = sorted(np.roots(np.polyder(p)).real)
r2 = 1 - ((TT - p(tt))**2).sum() / ((TT - TT.mean())**2).sum()
lesson_model = -0.0252 * t**3 + 0.673 * t**2 - 3.00 * t + 49.6

checks = {
    "A model": VA == 4 * x**3 - 72 * x**2 + 320 * x and expand(4 * x * (x - 10) * (x - 8)) == VA,
    "A table": [VA.subs(x, k) for k in range(1, 8)] == [252, 384, 420, 384, 300, 192, 84],
    "A refine": approx(VA.subs(x, Rational('2.9')), 420.0, 0.05) and approx(VA.subs(x, Rational('3.1')), 419.2, 0.05),
    "A true max near 2.95, V≈420": approx(VA_max_x, 2.945, 0.01) and approx(VA.subs(x, VA_max_x), 420.1, 0.1),
    "B differences": diffs([5, 4, 9, 26, 61], 3) == [[-1, 5, 17, 35], [6, 12, 18], [6, 6]],
    "C fit": fit_cubic([0, 1, 2, 3], [5, 4, 9, 26]) == {a: 1, b: 0, c: -2, d: 5},
    "C check t=4": (t**3 - 2 * t + 5).subs(t, 4) == 61,
    "C elimination numbers": (3 * 1 + 0 == 3) and (5 * 1 + 0 == 5),
    "D regression coeffs": all(approx(coef[i], v, tol) for i, (v, tol) in enumerate([(-0.0252, 5e-4), (0.673, 5e-3), (-3.00, 5e-3), (49.6, 0.05)])),
    "D R2≈0.96": approx(r2, 0.96, 0.005),
    "D turning points": approx(crit[0], 2.6, 0.05) and approx(p(crit[0]), 46, 0.5) and approx(crit[1], 15.2, 0.05) and approx(p(crit[1]), 71, 0.5),
    "D T(10)≈61.7": approx(lesson_model.subs(t, 10), 61.7, 0.1) and approx(p(10), 61.7, 0.1),
    "D T(24)≈17": approx(lesson_model.subs(t, 24), 17, 1.0) and approx(p(24), 17, 0.5),
    "D fitted values": np.allclose(p(tt).round(1), [49.6, 46.8, 55.8, 67.0, 70.7, 57.2]),
    "D clock times": approx(2.6 * 60, 156, 1) and approx((15.2 - 15) * 60, 12, 1),  # 2:36 ≈ 2:40 a.m.; 3:12 ≈ 3:10 p.m.
    # practice
    "(a) model": Va == 4 * x**3 - 100 * x**2 + 600 * x and expand(4 * x * (x - 15) * (x - 10)) == Va,
    "(b) table": [Va.subs(x, k) for k in range(1, 8)] == [504, 832, 1008, 1056, 1000, 864, 672],
    "(b) true max near 4": approx(max(real_roots(Poly(diff(Va, x), x)), key=lambda r: Va.subs(x, r) if 0 < r < 10 else -1), 3.92, 0.01),
    "(c) values": approx(Va.subs(x, Rational('1.8')), 779.3, 0.05) and approx(Va.subs(x, Rational('1.9')), 806.4, 0.05) and approx(Va.subs(x, Rational('1.85')), 793.1, 0.05),
    "(c) answer 1.9": any(1 < r < 2 and round(float(r), 1) == 1.9 for r in real_roots(Poly(Va - 800, x))),
    "(d) differences": diffs([3, 1, 7, 27, 67], 3) == [[-2, 6, 20, 40], [8, 14, 20], [6, 6]],
    "(e) fit": fit_cubic([0, 1, 2, 3], [3, 1, 7, 27]) == {a: 1, b: 1, c: -4, d: 3} and (x**3 + x**2 - 4 * x + 3).subs(x, 4) == 67,
    "(e) reduced equations": (4 * 1 + 2 * 1 - 4 == 2) and (9 * 1 + 3 * 1 - 4 == 8),
    "(f) differences": diffs([2, 5, 14, 29, 50], 2) == [[3, 9, 15, 21], [6, 6, 6]] and [3 * k**2 + 2 for k in range(5)] == [2, 5, 14, 29, 50],
    "(g) T(18)": approx(lesson_model.subs(t, 18), 66.7, 0.1) and approx(-0.0252 * 5832, -147.0, 0.05) and approx(0.673 * 324, 218.1, 0.05),
    "(g) T(30)": approx(lesson_model.subs(t, 30), -115, 1) and approx(-0.0252 * 27000, -680.4, 0.05) and approx(0.673 * 900, 605.7, 0.05),
    "(h) model and table": Vh == 12 * x**2 - 2 * x**3 and [Vh.subs(x, k) for k in range(1, 6)] == [10, 32, 54, 64, 50],
    "(h) exact max at 4": real_roots(Poly(diff(Vh, x), x)) == [0, 4] and Vh.subs(x, 4) == 64 and approx(Vh.subs(x, Rational('3.9')), 63.9, 0.05) and approx(Vh.subs(x, Rational('4.1')), 63.9, 0.05),
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
