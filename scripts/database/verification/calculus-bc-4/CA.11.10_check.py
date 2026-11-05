"""CA.11.10 checks: forces recomputed by sympy from the plate geometry (and independently
from 'pressure at the centroid depth x area'); centroids recomputed by sympy double
integrals over the region (independent of the single-variable formulas used in the lesson)."""
import sympy as sp

h, x, y = sp.symbols('h x y', real=True)
rg = 1000 * sp.Rational(98, 10)     # 9800
dl = sp.Rational(624, 10)           # 62.4
res = []

def centroid(lo_y, hi_y, a, b):
    A = sp.integrate(sp.integrate(1, (y, lo_y, hi_y)), (x, a, b))
    mx = sp.integrate(sp.integrate(x, (y, lo_y, hi_y)), (x, a, b))
    my = sp.integrate(sp.integrate(y, (y, lo_y, hi_y)), (x, a, b))
    return sp.simplify(A), sp.simplify(mx / A), sp.simplify(my / A)

# Example A
FA = sp.integrate(rg*h*3, (h, 4, 6))
res.append(("A", FA == 294000 and rg*5*6 == 294000 and rg*3 == 29400))
# Example B: triangle base 6 at surface, vertex at depth 4
w = 6*(4 - h)/4
FB = sp.integrate(dl*h*w, (h, 0, 4))
res.append(("B", sp.simplify(w - sp.Rational(3, 2)*(4 - h)) == 0 and FB == sp.Rational(9984, 10) and dl*sp.Rational(4, 3)*12 == FB
            and sp.integrate(4*h - h**2, (h, 0, 4)) == sp.Rational(32, 3) and dl*sp.Rational(3, 2) == sp.Rational(936, 10)))
# Example C
A, xb, yb = centroid(0, 4 - x**2, 0, 2)
res.append(("C", A == sp.Rational(16, 3) and xb == sp.Rational(3, 4) and yb == sp.Rational(8, 5)
            and sp.integrate(16 - 8*x**2 + x**4, (x, 0, 2)) == sp.Rational(256, 15) and 4 - 0.75**2 > 1.6))
# Example D
A, xb, yb = centroid(x**2, 2*x, 0, 2)
res.append(("D", A == sp.Rational(4, 3) and xb == 1 and yb == sp.Rational(8, 5) and sp.expand(2*x - x**2 - (1 - (x - 1)**2)) == 0))
# (a)
res.append(("(a)", rg*3 == 29400 and rg*3*50 == 1470000))
# (b)
res.append(("(b)", sp.integrate(rg*h*2, (h, sp.Rational(1, 2), 2)) == 36750))
# (c)
Fc = sp.integrate(dl*h*sp.Rational(4, 3)*h, (h, 0, 3))
res.append(("(c)", Fc == sp.Rational(7488, 10) and dl*2*6 == Fc and dl*sp.Rational(4, 3) == sp.Rational(832, 10)))
# (d)
Fd = sp.integrate(rg*h*2*sp.sqrt(4 - h**2), (h, 0, 2))
res.append(("(d)", sp.simplify(Fd - sp.Rational(156800, 3)) == 0 and round(float(Fd)) == 52267
            # independent: centroid depth of semicircle 4r/(3pi) times area pi r^2/2
            and sp.simplify(rg*(4*2/(3*sp.pi))*(sp.pi*4/2) - Fd) == 0))
# (e)
ms = [(2, -1, 4), (5, 3, 1), (3, 2, -2)]
My = sum(m*a for m, a, b in ms); Mx = sum(m*b for m, a, b in ms); M = sum(m for m, a, b in ms)
res.append(("(e)", My == 19 and Mx == 7 and M == 10 and (sp.Rational(My, M), sp.Rational(Mx, M)) == (sp.Rational(19, 10), sp.Rational(7, 10))))
# (f)
A, xb, yb = centroid(0, sp.sqrt(x), 0, 4)
res.append(("(f)", A == sp.Rational(16, 3) and xb == sp.Rational(12, 5) and yb == sp.Rational(3, 4)))
# (g)
A, xb, yb = centroid(x**2, 4, -2, 2)
res.append(("(g)", A == sp.Rational(32, 3) and xb == 0 and yb == sp.Rational(12, 5)))
# (h)
wh = 8 - sp.Rational(4, 3)*h
Fh = sp.integrate(rg*h*wh, (h, 0, 3))
# independent: trapezoid centroid depth = H(b1 + 2 b2)/(3(b1 + b2)) with b1 = 8 at top, b2 = 4 at bottom
cd = sp.Rational(3)*(8 + 2*4) / (3*(8 + 4)); area = sp.Rational(8 + 4, 2)*3
res.append(("(h)", wh.subs(h, 3) == 4 and Fh == 235200 and rg*cd*area == Fh))
for n, ok in res:
    print(n, ok)
