import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve

x, y = symbols("x y")
items = []
tol = 1e-3
# Symmetric points figure: A(-3,1), B(3,1), l: x=0, C(0,3.5)
A, B, C = (-3, 1), (3, 1), (0, 3.5)
items.append(("sym CA = CB", close(dist(C, A), dist(C, B))))
# Theorem 16 figures
for Cc, Dd in (((3, 3), (3, -2)), ((3, 4), (3, 1.5))):
    A, B = (0, 0), (6, 0)
    items.append((f"T16 C{Cc} D{Dd} equidistant", close(dist(Cc, A), dist(Cc, B)) and close(dist(Dd, A), dist(Dd, B))))
# Construction 6: P(2,3), arc r=4 meets y=0 at A, B; C(2,-3) with CA = CB = 4
P, A, B, C = (2, 3), (-0.6458, 0), (4.6458, 0), (2, -3)
items.append(("C6 PA = PB = 4", abs(dist(P, A) - 4) < tol and abs(dist(P, B) - 4) < tol))
items.append(("C6 CA = CB = 4", abs(dist(C, A) - 4) < tol and abs(dist(C, B) - 4) < tol))
items.append(("C6 PC vertical (perp to l)", P[0] == C[0]))
items.append(("C6 arc ranges contain directions", 210 < math.degrees(math.atan2(A[1] - P[1], A[0] - P[0])) % 360 < 330
              and -60 < math.degrees(math.atan2(C[1] - A[1], C[0] - A[0])) < -30
              and 210 < math.degrees(math.atan2(C[1] - B[1], C[0] - B[0])) % 360 < 240))
# Example A
xs = solve(Eq(3 * x + 4, 5 * x - 6), x)
items.append(("ExA x=5, PA=19", xs == [5] and 3 * 5 + 4 == 19 and 5 * 5 - 6 == 19))
A, B, P = (0, 0), (20, 0), (10, 16.1555)
items.append(("ExA figure PA = PB = 19", abs(dist(P, A) - 19) < tol and abs(dist(P, B) - 19) < tol))
# Example B
A, B, P, Q = (0, 0), (12, 0), (6, 4.5), (6, -8)
items.append(("ExB PA=PB=7.5, QA=QB=10", close(dist(P, A), 7.5) and close(dist(P, B), 7.5) and close(dist(Q, A), 10) and close(dist(Q, B), 10)))
items.append(("ExB AM = 6, angle 90", close(dist(A, (6, 0)), 6) and close(angle(P, (6, 0), A), 90)))
# Example C: generic numeric check
items.append(("ExC P on bisector equidistant", close(dist((3, 7), (0, 0)), dist((3, 7), (6, 0)))))
# (a)
ys = solve(Eq(2 * y + 9, 4 * y - 3), y)
items.append(("(a) y=6, PJ=21", ys == [6] and 2 * 6 + 9 == 21))
# (b) A(0,0) B(10,0) C(5,6) D(5,2.5)
A, B, C, D, E = (0, 0), (10, 0), (5, 6), (5, 2.5), (5, 0)
items.append(("(b) CA=CB, DA=DB", close(dist(C, A), dist(C, B)) and close(dist(D, A), dist(D, B))))
items.append(("(b) AE=5, angle CEA=90", close(dist(A, E), 5) and close(angle(C, E, A), 90)))
# (c) x = 4, (2,5) -> (6,5)
items.append(("(c) midpoint x = 4", (1 + 7) / 2 == 4))
items.append(("(c) reflection of (2,5) in x=4 is (6,5)", (2 * 4 - 2, 5) == (6, 5)))
# (d) QA != QB -> not on perpendicular bisector
items.append(("(d)", 5 != 7))
# (e) generic: A(0,0) B(6,0) M(3,0) P(3,3.5)
items.append(("(e) PM perp AB", close(angle((3, 3.5), (3, 0), (0, 0)), 90)))
# (g)
A, B, T = (0, 0), (8, 4), (6, -2)
items.append(("(g) TA = TB = sqrt40", close(dist(T, A), math.sqrt(40)) and close(dist(T, B), math.sqrt(40))))
# uniqueness: points (t, -2) with equal distances: t^2 + 4 = (t-8)^2 + 36 -> unique t
t = symbols("t")
items.append(("(g) unique point on highway", solve(Eq(t ** 2 + 4, (t - 8) ** 2 + 36), t) == [6]))
# Theorem 16 and Construction 6 checked against Jacobs-Geo Ch. 6 L. 1 pp. 212-213.
report(items)
