"""CA.11.8 checks: each volume by shells (sympy) and, independently, by washers/discs
(sympy) or by a direct numeric volume (midpoint shell sums / Pappus-free numeric
integration of cross-sections)."""
import math
import sympy as sp

x, y = sp.symbols('x y', positive=True)
pi = sp.pi
sh = lambda r, h, a, b, v=x: sp.integrate(2*pi*r*h, (v, a, b))

def mid_shells(r, h, a, b, n=40):
    d = (b - a) / n
    return sum(2*math.pi*r(a + (k + .5)*d)*h(a + (k + .5)*d)*d for k in range(n))

def num_washer_y(R, r, c, d, n=4000):
    # pi * int (R^2 - r^2) dy numerically
    s = (d - c) / n
    return sum(math.pi*(R(c + (k+.5)*s)**2 - r(c + (k+.5)*s)**2)*s for k in range(n))

res = []
# Example A: y=4x-x^3 about y-axis; independent: washers need inverse -> numeric via horizontal slices
VA = sh(x, 4*x - x**3, 0, 2)
# numeric washer check: for each y in (0, ymax), x-range where 4x-x^3 >= y within [0,2]
ymax = float((4*x - x**3).subs(x, 2/sp.sqrt(3)))
def xs_at(yv):
    roots = sorted(float(r) for r in sp.Poly(-x**3 + 4*x - yv, x).nroots() if abs(sp.im(r)) < 1e-12 and 0 <= float(sp.re(r)) <= 2.0000001)
    return roots[0], roots[-1]
N = 400; s = ymax / N; Vnum = 0
for k in range(N):
    yv = (k + .5)*s
    a, b = xs_at(yv)
    Vnum += math.pi*(b*b - a*a)*s
res.append(("A", VA == sp.Rational(128, 15)*pi and round(float(VA), 2) == 26.81
            and round(mid_shells(lambda t: t, lambda t: 4*t - t**3, 0, 2), 2) == 26.82 and abs(Vnum - float(VA)) < 0.01
            and abs(4*1.2 - 1.2**3 - 3.072) < 1e-12))
# Example B
VB = sh(x + 1, sp.sqrt(x) - x**2, 0, 1)
VBw = pi*sp.integrate((sp.sqrt(y) + 1)**2 - (y**2 + 1)**2, (y, 0, 1))
res.append(("B", sp.solve(sp.sqrt(x) - x**2, x) == [1] and sp.simplify(VB - sp.Rational(29, 30)*pi) == 0 and sp.simplify(VBw - VB) == 0
            and sp.integrate(x**sp.Rational(3, 2) - x**3 + sp.sqrt(x) - x**2, (x, 0, 1)) == sp.Rational(2, 5) - sp.Rational(1, 4) + sp.Rational(2, 3) - sp.Rational(1, 3)))
# Example C
VC = sh(y, y**sp.Rational(1, 3), 0, 8, y)
VCw = pi*sp.integrate(64 - x**6, (x, 0, 2))
res.append(("C", VC == sp.Rational(768, 7)*pi and VCw == VC and abs(5**(1/3) - 1.71) < 1e-3))
# Example D
VD = sh(x, sp.sin(x**2), 0, sp.sqrt(pi))
res.append(("D", sp.simplify(VD - 2*pi) == 0 and round(mid_shells(lambda t: t, lambda t: math.sin(t*t), 0, math.sqrt(math.pi)), 3) == 6.286))
# Practice (independent check: washers/disc where easy, otherwise numeric)
Va = sh(x, sp.sqrt(x), 0, 4)
Vaw = pi*sp.integrate(16 - y**4, (y, 0, 2))   # about y-axis: outer 4, inner y^2
res.append(("(a)", Va == sp.Rational(128, 5)*pi and Vaw == Va))
Vb = sh(x, 2*x - x**2, 0, 2)
Vbw = pi*sp.integrate((1 + sp.sqrt(1 - y))**2 - (1 - sp.sqrt(1 - y))**2, (y, 0, 1))
res.append(("(b)", Vb == sp.Rational(8, 3)*pi and sp.simplify(Vbw - Vb) == 0))
Vc = sh(x, x - x**2/2, 0, 2)
Vcw = pi*sp.integrate(2*y - y**2, (y, 0, 2))   # outer sqrt(2y), inner y
res.append(("(c)", Vc == sp.Rational(4, 3)*pi and Vcw == Vc and sp.solve(x - x**2/2, x) == [2]))
Vd = sh(x, 1/x, 1, 3)
Vdw = pi*sp.integrate(9 - 1, (y, 0, sp.Rational(1, 3))) + pi*sp.integrate(1/y**2 - 1, (y, sp.Rational(1, 3), 1))
res.append(("(d)", Vd == 4*pi and sp.simplify(Vdw - Vd) == 0))
Ve = sh(x, sp.exp(-x**2), 0, 1)
res.append(("(e)", sp.simplify(Ve - pi*(1 - sp.exp(-1))) == 0 and round(float(Ve), 3) == 1.986
            and abs(mid_shells(lambda t: t, lambda t: math.exp(-t*t), 0, 1, 2000) - float(Ve)) < 1e-5))
Vf = sh(4 - x, x**2, 0, 2)
# about x=4, region 0<=x<=2 under x^2: horizontal slice at y has x from sqrt(y) to 2; radii 4-2=2 (inner) and 4-sqrt(y) (outer)
Vfw = pi*sp.integrate((4 - sp.sqrt(y))**2 - 2**2, (y, 0, 4))
res.append(("(f)", Vf == sp.Rational(40, 3)*pi and sp.simplify(Vfw - Vf) == 0 and 2*(sp.Rational(32, 3) - 4) == sp.Rational(40, 3)))
Vg = sh(y, 4*y - y**2, 0, 4, y)
# independent: discs/washers in x about the x-axis: for x in [0,4], y from 2-sqrt(4-x) to 2+sqrt(4-x)
Vgw = pi*sp.integrate((2 + sp.sqrt(4 - x))**2 - (2 - sp.sqrt(4 - x))**2, (x, 0, 4))
res.append(("(g)", Vg == sp.Rational(128, 3)*pi and sp.simplify(Vgw - Vg) == 0 and sp.solve(4*y - y**2, y) == [4]))
Vh1 = sh(x, x**3 + x, 0, 1)
Vh2 = pi*sp.integrate((x**3 + x)**2, (x, 0, 1))
# independent numeric check of Vh1 by washers: for y in (0,2), inner radius = inverse of x^3+x, outer = 1
inv = lambda yv: float(sp.nsolve(x**3 + x - yv, x, 0.5))
Nh = 400; s = 2/Nh
Vh1num = sum(math.pi*(1 - inv((k + .5)*s)**2)*s for k in range(Nh))
res.append(("(h)", Vh1 == sp.Rational(16, 15)*pi and Vh2 == sp.Rational(92, 105)*pi and abs(Vh1num - float(Vh1)) < 1e-3))
for n, ok in res:
    print(n, ok)
