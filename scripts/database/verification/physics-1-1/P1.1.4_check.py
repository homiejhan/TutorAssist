import sympy as sp
import numpy as np
t = sp.symbols("t")
out = []
# motion diagram dots x = 0.5 t^2
out.append(("diagram", [k + 0.5 * k**2 for k in range(5)] == [0, 1.5, 4, 7.5, 12] and len(set(np.diff([k + 0.5 * k**2 for k in range(5)]))) == 4))
# A
vA = lambda s: 2 * s if s <= 2 else (4 if s <= 5 else 4 - 2 * (s - 5))
ts = np.linspace(0, 7, 70001)
vs = np.array([vA(s) for s in ts])
def area(t0, t1):
    m = (ts >= t0) & (ts <= t1)
    return np.trapezoid(vs[m], ts[m])
out.append(("A slopes", (vA(2) - vA(0)) / 2 == 2 and vA(5) - vA(2) == 0 and (vA(7) - vA(5)) / 2 == -2))
out.append(("A positions", abs(3 + area(0, 2) - 7) < 1e-6 and abs(3 + area(0, 5) - 19) < 1e-6 and abs(3 + area(0, 7) - 23) < 1e-6))
out.append(("A a-area", 2 * 2 + 0 - 2 * 2 == 0 and vA(7) == 0))
# B
xB = 8 * t - 2 * t**2
vB = sp.diff(xB, t)
out.append(("B", vB.subs(t, 0) == 8 and vB.subs(t, 2) == 0 and vB.subs(t, 4) == -8 and xB.subs(t, 2) == 8
            and xB.subs(t, 4) == 0 and sp.diff(vB, t) == -4 and sp.integrate(vB, (t, 0, 4)) == 0))
# C
x1 = sp.Rational(3, 2) * t**2
x2 = 24 + 12 * (t - 4)
x3 = 96 + 12 * (t - 10) - 2 * (t - 10)**2
out.append(("C continuity", x1.subs(t, 4) == x2.subs(t, 4) == 24 and x2.subs(t, 10) == x3.subs(t, 10) == 96
            and sp.diff(x1, t).subs(t, 4) == 12 and sp.diff(x3, t).subs(t, 10) == 12))
out.append(("C end", x3.subs(t, 13) == 114 and sp.diff(x3, t).subs(t, 13) == 0))
out.append(("C acc", 12 / 4.0 == 3.0 and -12 / 3.0 == -4.0 and 0.5 * 4 * 12 + 6 * 12 + 0.5 * 3 * 12 == 114))
# Practice (a)-(b)
va = lambda s: 6 - 2 * s if s <= 5 else -4
ts = np.linspace(0, 8, 80001); vs = np.array([va(s) for s in ts])
disp = np.trapezoid(vs, ts)
out.append(("(a)", (va(5) - va(0)) / 5 == -2 and abs(disp + 7) < 1e-6))
xs = 2 + np.concatenate([[0], np.cumsum((vs[1:] + vs[:-1]) / 2 * np.diff(ts))])
out.append(("(b)", abs(xs[-1] + 5) < 1e-6 and abs(xs.max() - 11) < 1e-6 and abs(ts[xs.argmax()] - 3) < 1e-3))
out.append(("(c)", 1.0 + 2 * 3 == 7.0 and 7.0 - 1 * 4 == 3.0))
# (d) concavity / slope signs on [0,4]
A = 4 * t - t**2 / 2; B = t**2 / 2; C = 2 * t
out.append(("(d)", all(sp.diff(A, t).subs(t, s) >= 0 for s in [0, 2, 4]) and sp.diff(A, t, 2) < 0
            and sp.diff(B, t, 2) > 0 and sp.diff(C, t, 2) == 0))
vmax = 1.5 * 2.0; tslow = vmax / 1.0
out.append(("(e)", vmax == 3.0 and tslow == 3.0 and 0.5 * 2 * 3 + 5 * 3 + 0.5 * 3 * 3 == 22.5))
out.append(("(f)", (7 - 5) / 4 == 0.5 and (4 - 0) / 4 == 1.0))
a = sp.symbols("a", positive=True)
dx = sp.Rational(1, 2) * t * (a * t)
out.append(("(g)", sp.simplify(dx.subs(t, 2 * t) / dx) == 4))
for n, ok in out:
    print(n, ok)
