"""A2.2.6 check — determinants (sympy .det()), properties, triangle areas.
Definitions checked against Foerster-AT §4-3 p.121 (ru - st) and §4-9 p.151 (expansion by
minors along the top row); area formula against Larson-PWL §7.8 p.129."""
import sympy as sp
from sympy import Matrix as M, Rational as R
x, a, b, c, d = sp.symbols('x a b c d')
res = []
res.append(("ExA", M([[5, -2], [3, 4]]).det() == 26 and M([[-6, 9], [2, -3]]).det() == 0))
D = M([[2, -1, 3], [1, 0, -2], [4, 5, 1]])
res.append(("ExB", D.det() == 44 and M([[0, -2], [5, 1]]).det() == 10 and M([[1, -2], [4, 1]]).det() == 9 and M([[1, 0], [4, 5]]).det() == 5 and 9 - 5 * (-7) == 44))
res.append(("ExC", 2*0*1 + (-1)*(-2)*4 + 3*1*5 == 23 and 3*0*4 + 2*(-2)*5 + (-1)*1*1 == -21 and 23 + 21 == 44 and M([[1, 0, -2], [2, -1, 3], [4, 5, 1]]).det() == -44))
T = M([[1, 2, 1], [5, 3, 1], [2, 6, 1]])
P1, P2, P3 = sp.Point(1, 2), sp.Point(5, 3), sp.Point(2, 6)
res.append(("ExD", T.det() == 15 and sp.Triangle(P1, P2, P3).area == R(15, 2) and sp.Line(P1, P2).distance(P3) == 15 / sp.sqrt(17) and P1.distance(P2) == sp.sqrt(17)))
res.append(("(a)", M([[6, 2], [-3, 4]]).det() == 30 and M([[-2, 5], [1, -3]]).det() == 1))
res.append(("(b)", M([[1, 2, 0], [3, -1, 4], [2, 0, 5]]).det() == -19 and -4 * M([[1, 2], [2, 0]]).det() + 5 * M([[1, 2], [3, -1]]).det() == -19))
res.append(("(c)", M([[2, 1, -1], [0, 3, 2], [1, -2, 4]]).det() == 37 and 2*3*4 + 1*2*1 + (-1)*0*(-2) == 26 and (-1)*3*1 + 2*2*(-2) + 1*0*4 == -11))
res.append(("(d)", set(sp.solve(sp.Eq(M([[x, 3], [2, x]]).det(), 10), x)) == {4, -4}))
G = M([[a, b], [c, d]])
res.append(("(e)", sp.simplify(M([[c, d], [a, b]]).det() + G.det()) == 0 and sp.simplify(M([[2*a, 2*b], [c, d]]).det() - 2 * G.det()) == 0 and M([[a, b], [a, b]]).det() == 0))
res.append(("(f)", M([[-2, 1, 1], [4, 3, 1], [1, 6, 1]]).det() == 24 and sp.Triangle(sp.Point(-2, 1), sp.Point(4, 3), sp.Point(1, 6)).area == 12))
res.append(("(g)", M([[1, 2, 1], [3, 8, 1], [5, 14, 1]]).det() == 0 and sp.Point.is_collinear(sp.Point(1, 2), sp.Point(3, 8), sp.Point(5, 14))))
res.append(("(h)", M([[0, 0, 1], [60, 0, 1], [20, 45, 1]]).det() == 2700 and R(1, 2) * 60 * 45 == 1350))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
