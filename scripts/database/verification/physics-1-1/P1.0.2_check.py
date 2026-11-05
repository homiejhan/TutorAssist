import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
import sympy as sp

x, x0, v0, v, t, a, K, m, F, r, T, L, g, G, m1, m2, h, P, A, k, M = sp.symbols(
    "x x0 v0 v t a K m F r T L g G m1 m2 h P A k M", positive=True)
out = []
# Example A
solA = sp.solve(sp.Eq(x, x0 + v0 * t + a * t**2 / 2), a)[0]
out.append(("A", sp.simplify(solA - 2 * (x - x0 - v0 * t) / t**2) == 0
            and solA.subs({x: 6, x0: 0, v0: 0, t: 2}) == 3))
# Example B
solB = [s for s in sp.solve(sp.Eq(K, m * v**2 / 2), v)]
out.append(("B symbolic", any(sp.simplify(s - sp.sqrt(2 * K / m)) == 0 for s in solB)))
out.append(("B value", abs(float(sp.sqrt(2 * 45 / 0.10)) - 30) < 1e-9 and abs(0.5 * 0.10 * 30**2 - 45) < 1e-9))
# Example C
Fg = lambda M1, R: G * M1 * m2 / R**2
out.append(("C", sp.simplify(Fg(2 * m1, 3 * r) / Fg(m1, r)) == sp.Rational(2, 9)))
# Example D
tD = sp.solve(sp.Eq(h, g * t**2 / 2), t)[0]
out.append(("D", sp.simplify(tD.subs(h, 4 * h) / tD) == 2
            and sf(float(tD.subs({h: 4.9, g: 9.8})), 2) == 1.0 and sf(float(tD.subs({h: 19.6, g: 9.8})), 2) == 2.0))
# Practice
out.append(("mistakes v=v0+at", sp.simplify(sp.solve(sp.Eq(v, v0 + a * t), a)[0] - (v - v0) / t) == 0))
out.append(("(a)", sp.simplify(sp.solve(sp.Eq(x, x0 + v * t), t)[0] - (x - x0) / v) == 0))
out.append(("(b)", any(sp.simplify(s - sp.sqrt(F * r / m)) == 0 for s in sp.solve(sp.Eq(F, m * v**2 / r), v))))
Lsol = sp.solve(sp.Eq(T, 2 * sp.pi * sp.sqrt(L / g)), L)[0]
out.append(("(c) symbolic", sp.simplify(Lsol - g * T**2 / (4 * sp.pi**2)) == 0))
out.append(("(c) value", sf(float(Lsol.subs({g: 9.8, T: 2.0})), 3) == 0.993))
Kf = lambda M_, V: M_ * V**2 / 2
out.append(("(d)(i)", sp.simplify(Kf(m, v / 2) / Kf(m, v)) == sp.Rational(1, 4)))
out.append(("(d)(ii)", sp.simplify(Kf(m / 2, 2 * v) / Kf(m, v)) == 2))
Pf = lambda F_, A_: F_ / A_
out.append(("(e)", sp.simplify(Pf(2 * F, 4 * A) / Pf(F, A)) == sp.Rational(1, 2)))
rs, Is = [1.0, 2.0, 3.0, 4.0], [144, 36, 16, 9.0]
out.append(("(f) fit", all(abs(I * R**2 - 144) < 1e-9 for R, I in zip(rs, Is))))
out.append(("(f) predict", abs(144 / 6.0**2 - 4.0) < 1e-12))
Fs = lambda mm, R: G * mm * M / R**2
out.append(("(g)", sp.simplify(Fs(3 * m, r / 2) / Fs(m, r)) == 12))
Us = lambda X: k * X**2 / 2
out.append(("(h)", sp.simplify(Us(2 * x) / Us(x)) == 4))
for n_, ok in out:
    print(n_, ok)
