import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve

x, y = symbols("x y")
items = []
# Transversal figure: l1 y=3, l2 y=0, t through P(2.5,3) and Q(0.5,0)
A, B, C, D = (-3, 3), (6, 3), (-3, 0), (6, 0)
T, U, P, Q = (3.7, 4.8), (-0.7, -1.8), (2.5, 3), (0.5, 0)
col = lambda p, q, r: abs((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) < 1e-9
items.append(("fig T, P, Q, U collinear", col(T, P, Q) and col(P, Q, U)))
ang = {1: angle(A, P, T), 2: angle(T, P, B), 3: angle(A, P, Q), 4: angle(Q, P, B),
       5: angle(C, Q, P), 6: angle(P, Q, D), 7: angle(C, Q, U), 8: angle(U, Q, D)}
# since l1 || l2 in the figure, the named pairs behave as the theorems say
items.append(("corresponding equal", all(close(ang[a], ang[b]) for a, b in ((1, 5), (2, 6), (3, 7), (4, 8)))))
items.append(("alt interior equal", close(ang[3], ang[6]) and close(ang[4], ang[5])))
items.append(("same side interior supplementary", close(ang[3] + ang[5], 180) and close(ang[4] + ang[6], 180)))
items.append(("alt exterior equal", close(ang[1], ang[8]) and close(ang[2], ang[7])))
# positions: 3,4 below l1 (interior), 5,6 above l2 (interior)
# Construction 7: O(0,0), P(2,3), K on OP; angle EOK = angle GPK
O, Pp, K, E, G, H = (0, 0), (2, 3), (3, 4.5), (1.5, 0), (3.5, 3), (2.8321, 4.2481)
items.append(("C7 K on OP", col(O, Pp, K)))
items.append(("C7 angle1 = angle2", close(angle(E, O, K), angle(G, Pp, K))))
F = (1.5 * math.cos(math.atan2(3, 2)), 1.5 * math.sin(math.atan2(3, 2)))
items.append(("C7 HG = EF (copied opening)", abs(dist(H, G) - dist(E, F)) < 1e-3 and abs(dist(Pp, H) - 1.5) < 1e-3))
items.append(("C7 arc at H covers G direction", -75 < math.degrees(math.atan2(G[1] - H[1], G[0] - H[0])) < -50))

# Example B rows
items.append(("ExB row2 115+65", 115 + 65 == 180))
items.append(("ExB row4 linear pair 64+116", 64 + 116 == 180))
# Example C
xs = solve(Eq(3 * x + 12, 5 * x - 20), x)
items.append(("ExC x=16, 60 deg", xs == [16] and 3 * 16 + 12 == 60 and 5 * 16 - 20 == 60))
# Example D: parallelogram A(0,0) B(6,0) C(8,3.5) D(2,3.5)
A, B, C, D = (0, 0), (6, 0), (8, 3.5), (2, 3.5)
items.append(("ExD AB=CD, AD=CB", close(dist(A, B), dist(C, D)) and close(dist(A, D), dist(C, B))))
items.append(("ExD BAC = DCA", close(angle(B, A, C), angle(D, C, A))))
items.append(("ExD AB || CD (slopes)", close((B[1] - A[1]) * (D[0] - C[0]), (D[1] - C[1]) * (B[0] - A[0]))))
# (b)(2): angles 6 and 8 are a linear pair at Q (QP, QU opposite rays) -> always 180; (b)(3): 3 + 5 = 180 is same side interior
items.append(("(b2) 6, 8 linear pair at Q", col(P, Q, U) and (Q[1] - P[1]) * (U[1] - Q[1]) > 0 and close(ang[6] + ang[8], 180)))
items.append(("(b3) 3 + 5 same side interior", close(ang[3] + ang[5], 180)))
# (b)(4): angle2 = angle8 means angle3 = angle5 via vertical angles
items.append(("(b4) vertical: 2=3, 8=5", close(ang[2], ang[3]) and close(ang[8], ang[5])))
# (c)
xs = solve(Eq(2 * x + 31, 4 * x - 7), x)
items.append(("(c) x=19, 69", xs == [19] and 2 * 19 + 31 == 69))
# (d)
ys = solve(Eq(3 * y + 10 + 2 * y - 5, 180), y)
items.append(("(d) y=35, 115 and 65", ys == [35] and 3 * 35 + 10 == 115 and 2 * 35 - 5 == 65))
# (e) bowtie: M midpoint of AD and BC -> AB || CD
r = math.radians
M = (0, 0); A = (3.5 * math.cos(r(160)), 3.5 * math.sin(r(160))); D = (3.5 * math.cos(r(-20)), 3.5 * math.sin(r(-20)))
B = (2.5 * math.cos(r(230)), 2.5 * math.sin(r(230))); C = (2.5 * math.cos(r(50)), 2.5 * math.sin(r(50)))
items.append(("(e) BAM = CDM", close(angle(B, A, M), angle(C, D, M))))
items.append(("(e) AB || CD", close((B[0] - A[0]) * (D[1] - C[1]), (B[1] - A[1]) * (D[0] - C[0]))))
# (g) 180 - 118 = 62
items.append(("(g)", 180 - 118 == 62))
# (h) conceptual: converse of Corollary 2 is Corollary 2 of Theorem 19 (GE.5.3; Jacobs-Geo Ch. 6 L. 4).
# Theorem 17, Corollaries 1-3: Jacobs-Geo Ch. 6 L. 2 p. 220; Construction 7: p. 225.
report(items)
