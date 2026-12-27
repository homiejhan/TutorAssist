import sympy as sp, math
from fractions import Fraction as F
x, y, b = sp.symbols('x y b')
mid = lambda P, Q: (F(P[0] + Q[0], 2), F(P[1] + Q[1], 2))
# Theorem figure: midsegment parallel and half (numeric)
A, B, C = (2, 4), (0, 0), (6, 0)
M, N = mid(A, B), mid(A, C)
print(M[1] == N[1] and (N[0] - M[0]) * 2 == C[0] - B[0])
# proof figure: P = N + (N - M) = (7, 2)
print((2*N[0] - M[0], 2*N[1] - M[1]) == (7, 2))
# Example A
sx = sp.solve(sp.Eq(2*(2*x + 1), 5*x - 4), x)[0]
print(sx == 6 and 2*sx + 1 == 13 and 5*sx - 4 == 26)
# Example B
print(180 - 52 - 71 == 57)
# Example C
sx = sp.solve(sp.Eq(((3*x + 2) + (x + 6)) / 2, 14), x)[0]
print(sx == 5 and 3*sx + 2 == 17 and sx + 6 == 11)
# Example D: numeric on the drawn quadrilateral, perimeter of midpoint quad = AC + BD
Q = [(0, 0), (6, -0.5), (7, 4), (1.5, 5)]
Mq = [((Q[i][0] + Q[(i+1) % 4][0]) / 2, (Q[i][1] + Q[(i+1) % 4][1]) / 2) for i in range(4)]
per = sum(math.dist(Mq[i], Mq[(i+1) % 4]) for i in range(4))
print(math.isclose(per, math.dist(Q[0], Q[2]) + math.dist(Q[1], Q[3])) and (10 + 7) == 17)
# trapezoid midsegment numeric: bottom 7 top 3 -> 5
T = [(0, 0), (7, 0), (5, 3), (2, 3)]
Mt, Nt = mid(T[0], T[3]), mid(T[1], T[2])
print(Nt[0] - Mt[0] == F(7 + 3, 2) and Mt[1] == Nt[1])
# (a)
print(F(23, 2) == F(23, 2))
# (b)
sx = sp.solve(sp.Eq(2*(x + 7), 3*x + 4), x)[0]
print(sx == 10 and sx + 7 == 17 and 3*sx + 4 == 34)
# (c)
sy = sp.solve(sp.Eq(4*y + 8, 6*y - 22), y)[0]
print(sy == 15 and 6*sy - 22 == 68)
# (d)
print((10 + 14 + 18) / 2 == 21)
# (e)
print((9 + 25) / 2 == 17)
# (f)
print(sp.solve(sp.Eq((30 + b) / 2, 21), b)[0] == 12)
# (g)
A, B, C = (0, 0), (8, 2), (4, 10)
M, N = mid(A, C), mid(B, C)
sl = lambda P, Q: F(Q[1] - P[1], Q[0] - P[0])
print(M == (2, 5) and N == (6, 6) and sl(M, N) == sl(A, B) == F(1, 4) and math.isclose(2*math.dist(M, N), math.dist(A, B)))
# (h)
print(12 + 16 == 28)
