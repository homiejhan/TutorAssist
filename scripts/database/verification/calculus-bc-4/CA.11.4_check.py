"""CA.11.4 checks: differentials recomputed with sympy from each formula; true changes
from direct evaluation."""
import math
import sympy as sp

x = sp.symbols('x', positive=True)
close = lambda a, b, tol=1e-9: abs(float(a) - float(b)) < tol
res = []
# Example A
f = x**3 - 2*x
dy = sp.diff(f, x).subs(x, 2) * sp.Rational(1, 10)
Dy = f.subs(x, sp.Rational(21, 10)) - f.subs(x, 2)
dy2 = sp.diff(f, x).subs(x, 2) * sp.Rational(1, 100)
Dy2 = f.subs(x, sp.Rational(201, 100)) - f.subs(x, 2)
res.append(("A", dy == 1 and Dy == sp.Rational(1061, 1000) and close(Dy - dy, 0.061)
            and dy2 == sp.Rational(1, 10) and Dy2 == sp.Rational(100601, 1000000) and abs(float(Dy2 - dy2) - 0.0006) < 1e-5
            and f.subs(x, sp.Rational(21, 10)) == sp.Rational(5061, 1000)))
# Example B
V = x**3
dV = sp.diff(V, x).subs(x, 5) * sp.Rational(2, 100)
res.append(("B", dV == sp.Rational(3, 2) and dV / 125 == sp.Rational(12, 1000)
            and sp.Rational(2, 100) / 5 == sp.Rational(4, 1000) and V.subs(x, sp.Rational(502, 100)) - 125 == sp.Rational(1506008, 1000000)))
# Example C
th = sp.symbols('th')
h = 50 * sp.tan(th)
dth = sp.pi / 360
dh = sp.diff(h, th).subs(th, sp.pi/3) * dth
true = 50*math.tan(math.radians(60.5)) - 50*math.tan(math.radians(60))
res.append(("C", sp.simplify(dh - 5*sp.pi/9) == 0 and close(dh, 1.745, 5e-4) and close(dth, 0.008727, 5e-7)
            and close(50*math.sqrt(3), 86.60, 5e-3) and close(dh / (50*sp.sqrt(3)), 0.0202, 5e-5)
            and close(50*math.tan(math.radians(60.5)), 88.37, 5e-3) and close(true, 1.77, 5e-3)
            and sp.diff(h, th).subs(th, sp.pi/3) * sp.Rational(1, 2) == 100))
# Example D
s, ds = sp.symbols('s ds', positive=True)
res.append(("D", sp.simplify(sp.diff(s**3, s)*ds / s**3 - 3*ds/s) == 0 and sp.solve(sp.Eq(3*ds, sp.Rational(3, 100)), ds) == [sp.Rational(1, 100)]
            and close(1.01**3, 1.0303, 5e-5) and close(1.01**3 - 1, 0.0303, 5e-5)))
# (a)
y = sp.sqrt(x**2 + 9)
res.append(("(a)", sp.diff(y, x).subs(x, 4) * sp.Rational(-2, 10) == sp.Rational(-16, 100)))
# (b)
f = x**4
Df = f.subs(x, sp.Rational(205, 100)) - 16
df = sp.diff(f, x).subs(x, 2) * sp.Rational(5, 100)
res.append(("(b)", Df == sp.Rational(166100625, 100000000) and df == sp.Rational(16, 10) and Df - df == sp.Rational(6100625, 100000000)))
# (c)
r = sp.symbols('r', positive=True)
Vc = sp.pi * r**2 * 12
dVc = sp.diff(Vc, r).subs(r, 4) * sp.Rational(5, 100)
res.append(("(c)", sp.simplify(dVc - sp.Rational(48, 10)*sp.pi) == 0 and close(dVc, 15.08, 5e-3) and sp.simplify(dVc / Vc.subs(r, 4)) == sp.Rational(25, 1000)))
# (d)
dA = sp.diff(x**2, x).subs(x, 12) * sp.Rational(5, 100)
res.append(("(d)", dA == sp.Rational(12, 10) and close(dA / 144 * 100, 0.8333, 5e-5)))
# (e)
Ve = sp.pi * r**2 * 9 / 3
dVe = sp.diff(Ve, r).subs(r, 4) * sp.Rational(1, 10)
res.append(("(e)", sp.simplify(dVe - sp.Rational(24, 10)*sp.pi) == 0 and close(dVe, 7.540, 5e-4) and sp.simplify(dVe / Ve.subs(r, 4)) == sp.Rational(5, 100)))
# (f)
dr = sp.symbols('dr', positive=True)
Ac = sp.pi * r**2
res.append(("(f)", sp.solve(sp.Eq(sp.simplify(sp.diff(Ac, r)*dr / Ac), sp.Rational(1, 100)), dr) == [r/200]))
# (g)
L = sp.symbols('L', positive=True)
T = 2*sp.pi*sp.sqrt(L/9.8)
rel = sp.simplify(sp.diff(T, L) * (L/100) / T)
T0 = T.subs(L, 1.2)
dT = sp.diff(T, L).subs(L, 1.2) * 0.012
res.append(("(g)", close(rel, 0.005) and close(T0, 2.199, 5e-4) and close(dT, 0.01099, 5e-6) and close(0.005*2.1987, 0.01099, 5e-6)))
# (h)
R = sp.symbols('R', positive=True)
I = 12 / R
dI = sp.diff(I, R).subs(R, 40) * sp.Rational(1, 2)
res.append(("(h)", dI == sp.Rational(-375, 100000) and I.subs(R, 40) == sp.Rational(3, 10) and abs(dI) / sp.Rational(3, 10) == sp.Rational(125, 10000)))
for n, ok in res:
    print(n, ok)
