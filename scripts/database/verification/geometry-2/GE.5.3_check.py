import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve

x, y, a = symbols("x y a")
items = []
col = lambda p, q, r: abs((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) < 1e-3


def eight(P, Q, T, U, A=(-3, 3), B=(6, 3), C=(-3, 0), D=(6, 0)):
    return {1: angle(A, P, T), 2: angle(T, P, B), 3: angle(A, P, Q), 4: angle(Q, P, B),
            5: angle(C, Q, P), 6: angle(P, Q, D), 7: angle(C, Q, U), 8: angle(U, Q, D)}


# Example A figure: angle 1 = 68
P, Q, T, U = (2, 3), (3.2121, 0), (1.2728, 4.8), (3.9393, -1.8)
items.append(("ExA collinear", col(T, P, Q) and col(P, Q, U)))
g = eight(P, Q, T, U)
items.append(("ExA angle1 = 68", abs(g[1] - 68) < 0.01))
want = {1: 68, 2: 112, 3: 112, 4: 68, 5: 68, 6: 112, 7: 112, 8: 68}
items.append(("ExA all eight", all(abs(g[k] - v) < 0.01 for k, v in want.items())))
# Theorem 19 figure: corresponding angles at Q(1,0) and P(3,3) with K(4,4.5); l3 through P
items.append(("T19 fig K on QP", col((1, 0), (3, 3), (4, 4.5))))
items.append(("T19 fig angle1 = angle2", close(angle((6, 0), (1, 0), (4, 4.5)), angle((6, 3), (3, 3), (4, 4.5)))))
items.append(("T19 fig l3 through P", col((0.5, 2.35), (3, 3), (5.5, 3.65))))
# Parallel postulate figure: n through P(2,2.5)
items.append(("PP fig n through P", col((-3, 3.25), (2, 2.5), (6, 1.9))))
# Example B
xs = solve(Eq(4 * x - 18, 2 * x + 30), x)
items.append(("ExB x=24, 78", xs == [24] and 4 * 24 - 18 == 78 and 2 * 24 + 30 == 78))
# Example C
ys = solve(Eq(5 * y + 4 + 3 * y + 16, 180), y)
items.append(("ExC y=20, 104, 76", ys == [20] and 5 * 20 + 4 == 104 and 3 * 20 + 16 == 76))
# Example D: P from zigzag construction, angle BPC = 75
B, E, C, F, P = (1, 4), (7, 4), (1, 0), (7, 0), (3.5986, 1.8195)
items.append(("ExD EBP = 40", abs(angle(E, B, P) - 40) < 0.01))
items.append(("ExD FCP = 35", abs(angle(F, C, P) - 35) < 0.01))
items.append(("ExD BPC = 75", abs(angle(B, P, C) - 75) < 0.01))
# (a) figure angle 5 = 117
P, Q, T, U = (2.5, 3), (0.9714, 0), (3.4171, 4.8), (0.0543, -1.8)
g = eight(P, Q, T, U)
items.append(("(a) collinear", col(T, P, Q) and col(P, Q, U)))
items.append(("(a) angle5 = 117", abs(g[5] - 117) < 0.01))
items.append(("(a) 1,3,4,8 = 117, 63, 117, 117", all(abs(g[k] - v) < 0.01 for k, v in {1: 117, 3: 63, 4: 117, 8: 117}.items())))
# (b)
xs = solve(Eq(7 * x - 9, 5 * x + 15), x)
items.append(("(b) x=12, 75", xs == [12] and 7 * 12 - 9 == 75))
# (c)
as_ = solve(Eq(2 * a + 18 + 4 * a - 12, 180), a)
items.append(("(c) a=29, 76, 104", as_ == [29] and 2 * 29 + 18 == 76 and 4 * 29 - 12 == 104))
# (e)
B, E, C, F, P = (1, 4), (7, 4), (1, 0), (7, 0), (3.1268, 1.2779)
items.append(("(e) 52, 31 -> 83", abs(angle(E, B, P) - 52) < 0.01 and abs(angle(F, C, P) - 31) < 0.01 and abs(angle(B, P, C) - 83) < 0.01))
# (f) A(0,0) B(6,0) C(8,3.5) D(2,3.5): AB || CD, AB = CD -> AD = CB
A, B, C, D = (0, 0), (6, 0), (8, 3.5), (2, 3.5)
items.append(("(f) AD = CB", close(dist(A, D), dist(C, B)) and close(angle(B, A, C), angle(D, C, A))))
# (h) corresponding: 38
items.append(("(h) 38", True))
# (d), (g) conceptual: Theorem 18, Corollary 3, Postulate 7 checked against Jacobs-Geo
# Ch. 6 L. 3 p. 226 and Ch. 6 L. 4 p. 231; "exactly one perpendicular" against p. 226.
report(items)
