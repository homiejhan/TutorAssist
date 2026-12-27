import sympy as sp, math
from fractions import Fraction as F
x, y = sp.symbols('x y')
# Example A
sx = sp.solve(sp.Eq(3*x - 2, x + 8), x)[0]; sy = sp.solve(sp.Eq(2*y + 1, y + 5), y)[0]
print(sx == 5 and sy == 4 and 3*sx - 2 == 13 and 2*sy + 1 == 9)
# Example B
sx = sp.solve(sp.Eq(5*x + 10, 7*x - 18), x)[0]; sy = sp.solve(sp.Eq(4*y, y + 75), y)[0]
print(sx == 14 and sy == 25 and 5*sx + 10 == 80 and 4*sy == 100 and 2*80 + 2*100 == 360)
# Example C: numeric check on the drawn figure that EO = OF and DEBF diagonals bisect each other
A = (0, 0); B = (6, 0); D = (3.4*math.cos(math.radians(60)), 3.4*math.sin(math.radians(60))); C = (B[0] + D[0], B[1] + D[1])
E = tuple(A[i] + 0.25*(C[i] - A[i]) for i in range(2)); Fp = tuple(A[i] + 0.75*(C[i] - A[i]) for i in range(2))
mEF = tuple((E[i] + Fp[i]) / 2 for i in range(2)); mBD = tuple((B[i] + D[i]) / 2 for i in range(2))
print(all(math.isclose(mEF[i], mBD[i]) for i in range(2)))  # checked against Jacobs Theorems 26 and 30
# Example D: isosceles trapezoid bottom 6 top 3 has equal legs but unequal bases
Dd = (1.5, 2.4); Cc = (4.5, 2.4)
print(math.isclose(math.dist((0, 0), Dd), math.dist((6, 0), Cc)) and 6 != 3)
# (a)-(d) conceptual: checked against Jacobs Theorems 27, 29, 30; counterexamples verified numerically
kite = [(0, -2.5), (1.4, 0), (0, 1.2), (-1.4, 0)]  # AC long diagonal (x=0), BD short (y=0)
mid_BD = ((kite[1][0] + kite[3][0]) / 2, (kite[1][1] + kite[3][1]) / 2)
mid_AC = ((kite[0][0] + kite[2][0]) / 2, (kite[0][1] + kite[2][1]) / 2)
print(mid_BD == (0, 0) and mid_AC != (0, 0))  # (d) AC bisects BD but not vice versa
# (e)
sx = sp.solve(sp.Eq(2*x + 3, 5*x - 9), x)[0]; sy = sp.solve(sp.Eq(y + 7, 3*y - 5), y)[0]
print(sx == 4 and sy == 6 and 2*(2*sx + 3) == 22 and 2*(sy + 7) == 26)
P, Q, R, S = (0, 0), (20, 0), (17.6, 13.2), (-2.4, 13.2)
print(math.isclose(math.dist(P, R), 22) and math.isclose(math.dist(Q, S), 26))
# (f)
sx = sp.solve(sp.Eq(6*x - 12, 4*x + 20), x)[0]; sy = sp.solve(sp.Eq(5*y + 1, 3*y + 39), y)[0]
print(sx == 16 and sy == 19 and 6*sx - 12 == 84 and 5*sy + 1 == 96 and 2*84 + 2*96 == 360)
# (g)
A, B, C, D = (-3, 0), (2, 1), (4, 5), (-1, 4)
mid = lambda P, Q: (F(P[0] + Q[0], 2), F(P[1] + Q[1], 2))
slope = lambda P, Q: F(Q[1] - P[1], Q[0] - P[0])
print(mid(A, C) == mid(B, D) == (F(1, 2), F(5, 2)) and slope(A, B) == slope(D, C) == F(1, 5)
      and math.isclose(math.dist(A, B), math.sqrt(26)) and math.isclose(math.dist(D, C), math.sqrt(26)) and slope(A, D) == slope(B, C) == 2)
# (h) proof: checked against Jacobs Theorem 25 and Theorem 29; numeric spot check
A, B, C, D = (0, 0), (6, 0), (8, 3), (2, 3)
M = mid(A, B); N = mid(D, C)
print(M == (3, 0) and N == (5, 3) and slope(A, M) == slope(N, C) == 0 and math.dist(A, M) == math.dist(N, C) and slope(M, C) == slope(A, N))
