"""A2.4.8 — recompute zeros, multiplicities, intercepts, test points, extrema and turning-point counts."""
from sympy import symbols, expand, roots, Poly, solve, diff, real_roots, Rational, sqrt, cbrt, N, factor_list, Abs

x = symbols("x")

def mults(P):
    return {k: v for k, v in roots(Poly(P, x)).items() if k.is_real}

def turning_points(P):
    """count real critical points where derivative changes sign."""
    d = diff(P, x)
    rs = sorted(set(float(r) for r in real_roots(Poly(d, x))))
    cnt = 0
    for r in rs:
        left = float(d.subs(x, r - 1e-3)); right = float(d.subs(x, r + 1e-3))
        if left * right < 0:
            cnt += 1
    return cnt

def end_behavior(P):
    p = Poly(P, x); n = p.degree(); a = p.all_coeffs()[0]
    left = "up" if (n % 2 == 0 and a > 0) or (n % 2 == 1 and a < 0) else "down"
    right = "up" if a > 0 else "down"
    return left, right

PA = x**3 - 7 * x + 6
PB = -x**4 + 4 * x**2
PC = -2 * (x - 1)**3 + 3
PD = x**3 - 4 * x**2 - 4 * x + 16
PE = -(x + 1) * (x - 2)**2
PF = (x + 2)**3 - 1
PH = x**3 + x**2 - 5 * x + 3

checks = {
    "A factorization": expand((x - 1) * (x + 3) * (x - 2) - PA) == 0,
    "A zeros mult 1": mults(PA) == {-3: 1, 1: 1, 2: 1},
    "A y-int": PA.subs(x, 0) == 6,
    "A test points": [PA.subs(x, v) for v in (-4, -2, Rational(3, 2), 3)] == [-30, 12, Rational(-9, 8), 12],
    "A end behavior down/up": end_behavior(PA) == ("down", "up"),
    "A two turning points": turning_points(PA) == 2,
    "A local max < 15 (window)": float(PA.subs(x, -sqrt(Rational(7, 3)))) < 15,
    "B factorization": expand(-x**2 * (x - 2) * (x + 2) - PB) == 0,
    "B mults": mults(PB) == {0: 2, 2: 1, -2: 1},
    "B end down/down": end_behavior(PB) == ("down", "down"),
    "B test points": [PB.subs(x, v) for v in (1, Rational(3, 2), 3)] == [3, Rational(63, 16), -45],
    "B local max at sqrt2 = 4": PB.subs(x, sqrt(2)) == 4 and set(solve(diff(PB, x), x)) == {0, sqrt(2), -sqrt(2)},
    "B three turning points": turning_points(PB) == 3,
    "C points": PC.subs(x, 0) == 5 and PC.subs(x, 2) == 1 and PC.subs(x, 1) == 3,
    "C x-intercept": abs(float(solve(PC, x)[0]) - (1 + float(cbrt(1.5)))) < 1e-9 and abs(float(solve(PC, x)[0]) - 2.14) < 0.01,
    "C no turning points": turning_points(PC) == 0,
    "C end up/down": end_behavior(expand(PC)) == ("up", "down"),
    "gold (x+1)^2(x-2) degree 3, tp at -1": Poly(expand((x + 1)**2 * (x - 2)), x).degree() == 3 and diff(expand((x + 1)**2 * (x - 2)), x).subs(x, -1) == 0,
    # practice
    "(a)": end_behavior(-3 * x**5 + 2 * x**2 - 7) == ("up", "down"),
    "(b)": end_behavior(2 * x**4 - x**3 + 5 * x) == ("up", "up"),
    "(c)": mults(expand(x * (x + 1)**3 * (x - 4)**2)) == {0: 1, -1: 3, 4: 2} and Poly(expand(x * (x + 1)**3 * (x - 4)**2), x).degree() == 6,
    "(d) factorization": expand((x - 4) * (x - 2) * (x + 2) - PD) == 0 and PD.subs(x, 0) == 16,
    "(d) test points": [PD.subs(x, v) for v in (-3, 0, 3, 5)] == [-35, 16, -5, 21],
    "(d) end down/up, 2 tps": end_behavior(PD) == ("down", "up") and turning_points(PD) == 2,
    "(d) local max in window": max(float(PD.subs(x, r)) for r in solve(diff(PD, x), x)) < 20,
    "(e) expanded": expand(PE) == -x**3 + 3 * x**2 - 4 and PE.subs(x, 0) == -4,
    "(e) mults": mults(expand(PE)) == {-1: 1, 2: 2},
    "(e) test points": [PE.subs(x, v) for v in (-2, 1, 3)] == [16, -2, -4],
    "(e) extrema": set(solve(diff(expand(PE), x), x)) == {0, 2} and PE.subs(x, 0) == -4 and PE.subs(x, 2) == 0,
    "(e) touches from below": all(float(PE.subs(x, v)) <= 0 for v in (1.5, 1.9, 2.1, 2.5)),
    "(f) intercepts": real_roots(Poly(PF, x)) == [-1] and PF.subs(x, 0) == 7 and PF.subs(x, -2) == -1,
    # (g): conceptual; checked against Stewart's end-behavior box (p. 263) and local-extrema principle (p. 270).
    # witness that quartics have 1 or 3 turning points in sample cases:
    "(g) witness": turning_points(x**4) == 1 and turning_points(x**4 - 5 * x**2 + 4) == 3,
    "(h) poly": expand((x + 3) * (x - 1)**2) == PH and PH.subs(x, 0) == 3 and mults(PH) == {-3: 1, 1: 2},
    "(h) graph local max in window": max(float(PH.subs(x, r)) for r in solve(diff(PH, x), x)) < 12,
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
