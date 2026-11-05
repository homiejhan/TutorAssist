"""A2.4.9 — recompute every table value, bracket, bisection step, interpolation and rounding from the statements."""
from sympy import symbols, Poly, real_roots, Rational, N, expand

x = symbols("x")

def val(P, v):
    return float(P.subs(x, Rational(str(v))))

def rz(P):
    return sorted(float(r) for r in real_roots(Poly(P, x)))

def bisect(P, a, b, steps):
    a, b = Rational(str(a)), Rational(str(b))
    hist = []
    for _ in range(steps):
        m = (a + b) / 2
        pm = P.subs(x, m)
        hist.append((float(m), float(pm)))
        if (pm > 0) == (P.subs(x, b) > 0):
            b = m
        else:
            a = m
    return float(a), float(b), hist

def approx_eq(u, v, tol=5e-4):
    return abs(u - v) <= tol

PA = x**3 - 3 * x - 1
PC = x**3 - 2 * x - 5
Pa = x**3 - 4 * x + 2
Pb = x**4 - 3 * x - 5
Pd = x**3 + x - 3
PV = expand(x * (10 - 2 * x) * (8 - 2 * x))
Ph = PV - 40

zA = rz(PA)
checks = {
    "A table": [val(PA, v) for v in (-2, -1, 0, 1, 2)] == [-3, 1, -1, -3, 1],
    "A brackets": len(zA) == 3 and -2 < zA[0] < -1 and -1 < zA[1] < 0 and 1 < zA[2] < 2,
    "A rational candidates fail": val(PA, 1) == -3 and val(PA, -1) == 1,
    "B tenths": approx_eq(val(PA, 1.8), -0.568) and approx_eq(val(PA, 1.9), 0.159),
    "B hundredths": approx_eq(val(PA, 1.87), -0.071) and approx_eq(val(PA, 1.88), 0.005) and approx_eq(val(PA, 1.875), -0.033),
    "B answer 1.88": round(zA[2], 2) == 1.88,
    "C bracket": val(PC, 2) == -1 and val(PC, 3) == 16,
    "C bisection values": [round(h[1], 3) for h in bisect(PC, 2, 3, 4)[2]] == [5.625, 1.891, 0.346, -0.351],
    "C final bracket": bisect(PC, 2, 3, 4)[:2] == (2.0625, 2.125),
    "C answer 2.1": round(rz(PC)[0], 1) == 2.1 and approx_eq(val(PC, 2.05), -0.485) and approx_eq(val(PC, 2.15), 0.638),
    "D interpolation 2.093": approx_eq(2 + 0.125 * 1 / (1 + 0.346), 2.093, 1e-3),
    "D sign check": approx_eq(val(PC, 2.09), -0.051) and approx_eq(val(PC, 2.10), 0.061) and approx_eq(val(PC, 2.095), 0.005),
    "D answer 2.09": round(rz(PC)[0], 2) == 2.09 and abs(rz(PC)[0] - 2.0946) < 5e-5,
    "gold (x-3)^2": val((x - 3)**2, 2) == 1 and val((x - 3)**2, 4) == 1,
    # practice
    "(a) table": [val(Pa, v) for v in range(-3, 4)] == [-13, 2, 5, 2, -1, 2, 17],
    "(a) brackets": [(-3, -2), (0, 1), (1, 2)] == [(int(r // 1), int(r // 1) + 1) for r in rz(Pa)],
    "(b) values": approx_eq(val(Pa, 1.6), -0.304) and approx_eq(val(Pa, 1.7), 0.113) and approx_eq(val(Pa, 1.65), -0.108),
    "(b) answer 1.7": round(rz(Pa)[2], 1) == 1.7,
    "(c) steps": [round(h[1], 3) for h in bisect(Pd, 1, 2, 5)[2]] == [1.875, 0.203, -0.451, -0.138, 0.029],
    "(c) final bracket rounds to 1.2": bisect(Pd, 1, 2, 5)[:2] == (1.1875, 1.21875) and round(rz(Pd)[0], 1) == 1.2,
    "(d) values": approx_eq(val(Pa, 0.5), 0.125) and approx_eq(val(Pa, 0.6), -0.184),
    "(d) interpolation 0.540": approx_eq(0.5 + 0.1 * 0.125 / (0.125 + 0.184), 0.540, 1e-3),
    "(d) sign check": approx_eq(val(Pa, 0.535), 0.013) and approx_eq(val(Pa, 0.545), -0.018),
    "(d) answer 0.54": round(rz(Pa)[1], 2) == 0.54,
    "(e)": set(rz(x**2 - 6 * x + 9)) == {3.0},
    "(f) 1.675": round(rz(Pa)[2], 3) == 1.675 and abs(rz(Pa)[2] - 1.67513) < 5e-6 and approx_eq(val(Pa, 1.675), -0.0006, 5e-5),
    "(g) expansion": PV == 4 * x**3 - 36 * x**2 + 80 * x,
    "(g) integer values": val(Ph, 2) == 8 and val(Ph, 3) == -16,
    "(g) tenths": approx_eq(val(Ph, 2.3), 2.23, 5e-3) and approx_eq(val(Ph, 2.4), -0.06, 5e-3) and approx_eq(val(Ph, 2.35), 1.10, 5e-3),
    "(g) answer 2.4": any(2 < r < 3 and round(r, 1) == 2.4 for r in rz(Ph)),
    "(g) V(2.4)": approx_eq(2.4 * 5.2 * 3.2, 39.94, 5e-3),
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
