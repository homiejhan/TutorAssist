# Verification for PC.12.1 — recomputes every example and answer from the problem statements.
import sympy as sp
from math import sqrt, isclose
x, y, z = sp.symbols('x y z')
def dist(P, Q): return sp.sqrt(sum((sp.nsimplify(a) - sp.nsimplify(b))**2 for a, b in zip(P, Q)))
def mid(P, Q): return tuple(sp.Rational(1, 2) * (sp.nsimplify(a) + sp.nsimplify(b)) for a, b in zip(P, Q))
def sphere(expr):
    """center, r^2 of x^2+y^2+z^2+Dx+Ey+Fz+G (leading coeffs 1)"""
    p = sp.Poly(sp.expand(expr), x, y, z)
    D, E, F = p.coeff_monomial(x), p.coeff_monomial(y), p.coeff_monomial(z)
    G = p.coeff_monomial(1)
    c = (-D / 2, -E / 2, -F / 2)
    return c, sum(ci**2 for ci in c) - G
out = []
# Example A: projections and distances of P(3,4,2)
P = (3, 4, 2)
out.append(("A proj", (P[0], P[1], 0) == (3, 4, 0) and (0, P[1], P[2]) == (0, 4, 2) and (P[0], 0, P[2]) == (3, 0, 2)))
out.append(("A dists", (abs(P[2]), abs(P[0]), abs(P[1])) == (2, 3, 4) and min(range(3), key=lambda i: abs(P[i])) == 2))
# Example B
A, B = (1, -2, 5), (7, 1, 3)
M = mid(A, B)
out.append(("B dist", dist(A, B) == 7))
out.append(("B mid", M == (4, sp.Rational(-1, 2), 4) and dist(A, M) == sp.Rational(7, 2)))
# Example C
r2 = dist((-1, 4, 2), (1, 3, 4))**2
out.append(("C", r2 == 9 and sp.expand((x + 1)**2 + (y - 4)**2 + (z - 2)**2 - 9).subs({x: 1, y: 3, z: 4}) == 0))
# Example D
e = x**2 + y**2 + z**2 - 4*x - 6*y - 2*z + 5
c, rr = sphere(e)
out.append(("D center/r", c == (2, 3, 1) and rr == 9))
sph = (x - 2)**2 + (y - 3)**2 + (z - 1)**2 - 9
out.append(("D same", sp.expand(sph - e) == 0))
out.append(("D xy", sp.expand(sph.subs(z, 0) - ((x - 2)**2 + (y - 3)**2 - 8)) == 0))
out.append(("D yz", sp.expand(sph.subs(x, 0) - ((y - 3)**2 + (z - 1)**2 - 5)) == 0))
out.append(("D xz", sp.expand(sph.subs(y, 0) - ((x - 2)**2 + (z - 1)**2)) == 0))
out.append(("D picture radius", isclose(2.828427, sqrt(8), rel_tol=1e-6)))
# Practice
# (a) start at origin: -3 x, +4 y, -2 z
Pa = (0 - 3, 0 + 4, 0 - 2)
out.append(("a", Pa == (-3, 4, -2) and (Pa[0], Pa[1], 0) == (-3, 4, 0) and abs(Pa[1]) == 4))
# (b)
d = dist((-2, 3, 1), (4, -1, 7))
out.append(("b", d == 2 * sp.sqrt(22) and round(float(d), 2) == 9.38 and mid((-2, 3, 1), (4, -1, 7)) == (1, 1, 4)))
# (c)
Pc, Qc, Rc = (2, 1, 0), (4, 3, 1), (4, -1, 0)
PQ, PR, QR = dist(Pc, Qc)**2, dist(Pc, Rc)**2, dist(Qc, Rc)**2
out.append(("c", (PQ, PR, QR) == (9, 8, 17) and PQ + PR == QR))
# (d) center (-1,2,4) tangent to xy-plane: r = |z|
out.append(("d", abs(4) == 4 and ((x + 1)**2 + (y - 2)**2 + (z - 4)**2 - 16).subs({x: -1, y: 2, z: 0}) == 0))
# (e)
ce = mid((3, -2, 5), (-1, 4, 1))
re2 = dist(ce, (3, -2, 5))**2
out.append(("e", ce == (1, 1, 3) and re2 == 17 and dist(ce, (-1, 4, 1))**2 == 17))
# (f)
c, rr = sphere(x**2 + y**2 + z**2 + 8*x - 2*y + 6*z + 10)
out.append(("f", c == (-4, 1, -3) and rr == 16))
# (g)
s = (x - 1)**2 + (y + 2)**2 + (z - 3)**2 - 25
out.append(("g xy", sp.expand(s.subs(z, 0) - ((x - 1)**2 + (y + 2)**2 - 16)) == 0))
out.append(("g yz", sp.expand(s.subs(x, 0) - ((y + 2)**2 + (z - 3)**2 - 24)) == 0 and round(sqrt(24), 2) == 4.90))
out.append(("g xz", sp.expand(s.subs(y, 0) - ((x - 1)**2 + (z - 3)**2 - 21)) == 0 and round(sqrt(21), 2) == 4.58))
# (h)
dd = (6 - 2)**2 + (7 - 3)**2 + (0.8 - 1)**2
out.append(("h", isclose(dd, 32.04) and dd <= 36 and round(sqrt(dd), 2) == 5.66))
for name, ok in out: print(name, ok)
