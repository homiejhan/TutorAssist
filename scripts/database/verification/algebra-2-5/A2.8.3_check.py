"""A2.8.3 Hyperbolas centered at the origin — recompute a, b, c, asymptote slopes, definition checks."""
import sympy as sp
from sympy import Rational as R, sqrt
x, y = sp.symbols('x y', real=True)
res = []

def dist(p, q):
    return sqrt((p[0] - q[0])**2 + (p[1] - q[1])**2)

def hyp(pos_den, neg_den, positive):
    """positive = 'x' or 'y'; returns a, b, c, slope of asymptotes."""
    a, b = sqrt(pos_den), sqrt(neg_den)
    c = sqrt(a**2 + b**2)
    slope = b / a if positive == 'x' else a / b
    return a, b, c, slope

# Example A: 25x^2 - 144y^2 = 3600
a, b, c, m = hyp(R(3600, 25), R(3600, 144), 'x')
res.append(("ExA", (a, b, c, m) == (12, 5, 13, R(5, 12))))
yy = sp.solve(sp.Eq(25*13**2 - 144*y**2, 3600), y)
res.append(("ExA x=13", sorted(yy) == [R(-25, 12), R(25, 12)] and round(float(R(25, 12)), 2) == 2.08 and round(float(R(5, 12)*13), 2) == 5.42))
# Example B: 4y^2 - 9x^2 = 36
a, b, c, m = hyp(R(36, 4), R(36, 9), 'y')
res.append(("ExB", (a, b, c, m) == (3, 2, sqrt(13), R(3, 2)) and round(float(c), 2) == 3.61))
res.append(("ExB def", (dist((0, 3), (0, -sqrt(13))) - dist((0, 3), (0, sqrt(13)))).simplify() == 6))
# Example C: vertices (0,±2), asymptotes ±2/5 x
res.append(("ExC", R(2, 5) == R(2) / 5 and 4 + 25 == 29))
# Example D: foci (±5,0), point (5, 16/3)
P = (5, R(16, 3))
d1, d2 = dist(P, (5, 0)), dist(P, (-5, 0))
res.append(("ExD", d1 == R(16, 3) and d2 == R(34, 3) and d2 - d1 == 6 and 25 - 9 == 16 and R(25, 9) - (R(16, 3))**2/16 == 1))
# (a)
res.append(("(a)", hyp(49, 36, 'x') == (7, 6, sqrt(85), R(6, 7))))
# (b)
res.append(("(b)", hyp(25, 144, 'y') == (5, 12, 13, R(5, 12))))
# (c) 4x^2 - y^2 = 16
a, b, c, m = hyp(R(16, 4), 16, 'x')
res.append(("(c)", (a, b, c, m) == (2, 4, 2*sqrt(5), 2) and round(float(c), 3) == 4.472))
# (d)
res.append(("(d)", 100 - 36 == 64))
# (e)
res.append(("(e)", hyp(1, 9, 'y')[3] == R(1, 3) and 1 + 9 == 10))
# (f)
res.append(("(f)", 24 / 2 == 12 and 169 - 144 == 25))
# (g) conjugate shares box, asymptotes ±2/3, c = sqrt(13)
res.append(("(g)", hyp(9, 4, 'x')[2] == sqrt(13) and hyp(4, 9, 'y')[2] == sqrt(13) and hyp(9, 4, 'x')[3] == R(2, 3) and hyp(4, 9, 'y')[3] == R(2, 3)))
# (h) 0.34 * 23.5 ≈ 8 -> a = 4, c = 5, b^2 = 9 ; x = 5 -> y = 9/4
res.append(("(h) 2a", round(0.34 * 23.5, 1) == 8.0))
yy = sp.solve(sp.Eq(R(25, 16) - y**2 / 9, 1), y)
res.append(("(h) y", sorted(yy) == [R(-9, 4), R(9, 4)]))
P = (5, R(9, 4))
res.append(("(h) def", dist(P, (5, 0)) == R(9, 4) and dist(P, (-5, 0)) == R(41, 4) and dist(P, (-5, 0)) - dist(P, (5, 0)) == 8))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
