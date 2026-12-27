"""A2.8.2 Ellipses centered at the origin — recompute a, b, c, vertices, foci and definition checks."""
import sympy as sp
from sympy import Rational as R, sqrt
res = []

def ellipse(dx, dy):
    """from x^2/dx + y^2/dy = 1 return orientation, a, b, c."""
    if dx > dy:
        a, b = sqrt(dx), sqrt(dy); ori = 'h'
    else:
        a, b = sqrt(dy), sqrt(dx); ori = 'v'
    return ori, a, b, sqrt(a**2 - b**2)

def dist(p, q):
    return sqrt((p[0] - q[0])**2 + (p[1] - q[1])**2)

# Example A: 16x^2 + 25y^2 = 1600
res.append(("ExA", ellipse(R(1600, 16), R(1600, 25)) == ('h', 10, 8, 6) and dist((0, 8), (6, 0)) == 10))
# Example B: 9x^2 + 4y^2 = 36
o, a, b, c = ellipse(R(36, 9), R(36, 4))
res.append(("ExB", (o, a, b, c) == ('v', 3, 2, sqrt(5)) and round(float(c), 2) == 2.24 and dist((2, 0), (0, sqrt(5))) == 3))
# Example C: foci (0,±6), co-vertices (±8,0)
res.append(("ExC", 8**2 + 6**2 == 100 and dist((8, 0), (0, 6)) == 10))
# Example D: foci (±3,0), through (3, 3.2)
d1 = dist((3, R(16, 5)), (3, 0)); d2 = dist((3, R(16, 5)), (-3, 0))
res.append(("ExD", d1 + d2 == 10 and R(9, 25) + R(256, 25) / 16 == 1 and d2 == R(34, 5)))
# (a)
res.append(("(a)", ellipse(36, 11) == ('h', 6, sqrt(11), 5)))
# (b)
res.append(("(b)", ellipse(25, 64) == ('v', 8, 5, sqrt(39))))
# (c) 25x^2 + 4y^2 = 100
o, a, b, c = ellipse(R(100, 25), R(100, 4))
res.append(("(c)", (o, a, b, c) == ('v', 5, 2, sqrt(21)) and round(float(c), 3) == 4.583))
# (d) vertices ±13, foci ±5
res.append(("(d)", 13**2 - 5**2 == 144))
# (e) foci (0,±3), 2a = 10
res.append(("(e)", 5**2 - 3**2 == 16))
# (f) x^2/9 + y^2/a2 = 1 through (1.8, 4)
a2 = sp.symbols('a2')
sol = sp.solve(sp.Eq(R(18, 10)**2 / 9 + 16 / a2, 1), a2)
res.append(("(f)", sol == [25] and 25 - 9 == 16))
# (g) foci (±4,0), vertices (±5,0), point (-3, 2.4)
P = (-3, R(12, 5))
d1, d2 = dist(P, (-4, 0)), dist(P, (4, 0))
res.append(("(g)", d1 == R(13, 5) and d2 == R(37, 5) and d1 + d2 == 10 and 25 - 16 == 9 and R(9, 25) + (R(12, 5))**2 / 9 == 1 and (R(12, 5))**2 == R(576, 100)))
# (h) 60 by 40
c = sqrt(30**2 - 20**2)
res.append(("(h)", c == 10*sqrt(5) and round(float(2*c), 1) == 44.7))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
