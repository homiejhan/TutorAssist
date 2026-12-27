import sympy as sp, math
from fractions import Fraction as F
x, y, a, b = sp.symbols('x y a b')
mid = lambda P, Q: (F(P[0] + Q[0], 2), F(P[1] + Q[1], 2))
slope = lambda P, Q: F(Q[1] - P[1], Q[0] - P[0])
# Example A
sx = sp.solve(sp.Eq(3*x + 11 + 5*x - 7, 180), x)[0]
A, B = 3*sx + 11, 5*sx - 7
print(sx == 22 and (A, B) == (77, 103) and A + B + A + B == 360)
# Example B
sx = sp.solve(sp.Eq(2*x + 1, 3*x - 4), x)[0]; sy = sp.solve(sp.Eq(y + 3, 3*y - 9), y)[0]
print(sx == 5 and sy == 6 and 2*(2*sx + 1) == 22 and 2*(sy + 3) == 18)
Pa, Pb, Pc, Pd = (0, 0), (17, 0), (19.353, 10.462), (2.353, 10.462)
print(abs(math.dist(Pa, Pc) - 22) < 0.01 and abs(math.dist(Pb, Pd) - 18) < 0.01)  # figure to scale
# Example C
Aa, Bb, Cc = (-2, -1), (4, 0), (6, 4)
E = mid(Aa, Cc); D = (2*E[0] - Bb[0], 2*E[1] - Bb[1])
print(E == (2, F(3, 2)) and D == (0, 3) and slope(Aa, Bb) == slope(D, Cc) == F(1, 6) and slope(Aa, D) == slope(Bb, Cc) == 2)
# (a)
print(180 - 117 == 63)
# (b)
sx = sp.solve(sp.Eq(4*x - 6, 2*x + 40), x)[0]
print(sx == 23 and 4*sx - 6 == 86 and 180 - (4*sx - 6) == 94)
# (c)
sx = sp.solve(sp.Eq(6*x + 4 + 3*x - 4, 180), x)[0]
print(sx == 20 and 6*sx + 4 == 124 and 3*sx - 4 == 56)
# (d)
sx = sp.solve(sp.Eq(3*x - 4, x + 10), x)[0]
print(sx == 7 and 2*(3*sx - 4) + 2*(2*sx - 3) == 56)
# (e)
sa = sp.solve(sp.Eq(4*a - 3, 2*a + 7), a)[0]; sb = sp.solve(sp.Eq(3*b, b + 12), b)[0]
print(2*(4*sa - 3) == 34 and 2*(3*sb) == 36)
W, X, Y, Z = (0, 0), (30, 0), (28.833, 18.018), (-1.167, 18.018)
print(abs(math.dist(W, Y) - 34) < 0.02 and abs(math.dist(X, Z) - 36) < 0.02)
# (f)
A1, B1, D1 = (1, 2), (7, 3), (2, 6)
cen = mid(B1, D1); C1 = (2*cen[0] - A1[0], 2*cen[1] - A1[1])
print(cen == (F(9, 2), F(9, 2)) and C1 == (8, 7) and slope(A1, B1) == slope(D1, C1) and slope(A1, D1) == slope(B1, C1) == 4)
# (g)
ABC = 180 - 70
print(180 - 70/2 - ABC/2 == 90)
# (h) conceptual: checked against Jacobs Theorems 25-26 and Cor. 2 to Thm 19; verify numerically on a non-special parallelogram
P = [(0, 0), (5, 0), (7, 3), (2, 3)]
Ec = ((P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2)
i_ = math.isclose(math.dist(P[0], P[2]), math.dist(P[1], P[3]))
def ang(V, U, W_):
    v1 = (U[0]-V[0], U[1]-V[1]); v2 = (W_[0]-V[0], W_[1]-V[1])
    return math.degrees(math.acos((v1[0]*v2[0]+v1[1]*v2[1]) / math.hypot(*v1) / math.hypot(*v2)))
ii = math.isclose(ang(P[0], P[1], P[3]) + ang(P[3], P[0], P[2]), 180)
iii = math.isclose(math.dist(P[0], Ec), math.dist(Ec, P[2]))
d1 = (P[2][0]-P[0][0], P[2][1]-P[0][1]); d2 = (P[3][0]-P[1][0], P[3][1]-P[1][1])
iv = math.isclose(d1[0]*d2[0] + d1[1]*d2[1], 0, abs_tol=1e-9)
print((i_, ii, iii, iv) == (False, True, True, False))
