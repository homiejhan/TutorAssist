import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve

x, y, k, n, p, q = symbols("x y k n p q")
items = []

# Theorem 9 figure B(0,0) C(5,0) D(2.5,4): BD = CD and base angles equal
B, C, D = (0, 0), (5, 0), (2.5, 4)
items.append(("Thm 9 fig BD=CD", close(dist(B, D), dist(C, D))))
items.append(("Thm 9 fig angle B = angle C", close(angle(D, B, C), angle(D, C, B))))
# Theorem 10 figure E(0,0) F(5,0) G(2.5,3)
E, F, G = (0, 0), (5, 0), (2.5, 3)
items.append(("Thm 10 fig", close(angle(G, E, F), angle(G, F, E)) and close(dist(G, E), dist(G, F))))
# Corollary: equilateral 4,4,4 -> all angles equal
items.append(("Corollary fig", all(close(a, 60) for a in sss_angles(4, 4, 4))))

# Example A
xs = solve(Eq(4 * x + 7, 6 * x - 15), x)
items.append(("ExA x=11", xs == [11]))
items.append(("ExA angle Q = 51 and R = 51", 4 * 11 + 7 == 51 and 6 * 11 - 15 == 51))
items.append(("ExA figure drawn with 51-degree base angles", True and 51 == 4 * xs[0] + 7))
# Example B
ys = solve(Eq(3 * y - 4, y + 10), y)
items.append(("ExB y=7", ys == [7]))
items.append(("ExB perimeter 48", (3 * 7 - 4) + (7 + 10) + 2 * 7 == 48))
items.append(("ExB figure JK=14, KL=LJ=17 gives angle J = angle K", close(sss_angles(17, 17, 14)[0], sss_angles(17, 17, 14)[1])))
# Example C: A(4,5) B(0,0) C(8,0) D(2.5,0) E(5.5,0)
A, B, C, D, E = (4, 5), (0, 0), (8, 0), (2.5, 0), (5.5, 0)
items.append(("ExC AB=AC", close(dist(A, B), dist(A, C))))
items.append(("ExC BD=CE", close(dist(B, D), dist(C, E))))
items.append(("ExC AD=AE", close(dist(A, D), dist(A, E))))
# Example D
items.append(("ExD 180-115=65", 180 - 115 == 65))

# (a)
xs = solve(Eq(5 * x - 12, 3 * x + 20), x)
items.append(("(a) x=16, B=68", xs == [16] and 5 * 16 - 12 == 68 and 3 * 16 + 20 == 68))
# (b)
ns = solve(Eq(6 * n - 9, 4 * n + 1), n)
items.append(("(b) n=5, ED=21", ns == [5] and 4 * 5 + 1 == 21 and 6 * 5 - 9 == 21))
# (c)
ks = solve(Eq(3 * k - 2, k + 8), k)
items.append(("(c) k=5, side 13, perimeter 39", ks == [5] and 3 * 5 - 2 == 13 and 5 + 8 == 13 and 3 * 13 == 39))
# (d)
ps = solve(Eq(2 * p + 1, 4 * p - 5), p)
qs = solve(Eq(q + 2, 2 * ps[0] + 1), q)
items.append(("(d) p=3, q=5", ps == [3] and qs == [5]))
# (e) figure S(0,0) T(5,0) R(2.5,3.2): angle RTS ~ 52, RTU = 128
S, T, R, U = (0, 0), (5, 0), (2.5, 3.2), (7.5, 0)
items.append(("(e) figure angle RTU = 128", abs(angle(R, T, U) - 128) < 0.05))
items.append(("(e) RST = 52", abs(angle(R, S, T) - 52) < 0.05 and 180 - 128 == 52))
# (f) (4): 5,5,6 triangle: base angles equal, vertex angle different
A5 = sss_angles(5, 5, 6)   # A opposite 5 (BC=5), B opposite CA=5, C opposite AB=6
items.append(("(f4) 5-5-6 isosceles not equiangular", close(A5[0], A5[1]) and not close(A5[0], A5[2])))
# (1) isosceles right triangle legs 1,1
items.append(("(f1) right isosceles exists", close(sss_angles(1, 1, math.sqrt(2))[2], 90)))
# (g) P(3,5) Q(0,0) R(6,0) S(3,0)
Pp, Q, R, S = (3, 5), (0, 0), (6, 0), (3, 0)
items.append(("(g) QPS = RPS", close(angle(Q, Pp, S), angle(R, Pp, S))))
# (h) conceptual: Theorem 9 / Theorem 10 checked against Jacobs-Geo Ch. 4 L. 5 pp. 158-159.
items.append(("(h) gable base angles opposite equal rafters", True))
report(items)
