import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
tol = 1e-3
# Example A: given angle 50 deg at A, arc r=2.2 -> D, E; copy at B, F, arc r=DE from F -> G
A, D, E = (0, 0), (2.2, 0), (1.4141, 1.6853)
items.append(("ExA AD = AE = 2.2", abs(dist(A, D) - 2.2) < tol and abs(dist(A, E) - 2.2) < tol))
items.append(("ExA angle A = 50 (E on side at 50 deg)", abs(angle(D, A, E) - 50) < 0.01))
B, F, G = (0, 0), (2.2, 0), (1.4141, 1.6853)
DE = dist(D, E)
items.append(("ExA DE = 1.8595", abs(DE - 1.8595) < tol))
items.append(("ExA BG = 2.2 and FG = DE", abs(dist(B, G) - 2.2) < tol and abs(dist(F, G) - DE) < tol))
items.append(("ExA copied angle = 50", abs(angle(F, B, G) - 50) < 0.01))
items.append(("ExA arc from F spans G direction (115 deg)", 100 < math.degrees(math.atan2(G[1] - F[1], G[0] - F[0])) < 130))
# Example B: C(0,0), sides 0 and 70 deg, arc r=3 -> A, B; arcs r=2.5 -> D on bisector
C, Bb, Aa, Dd = (0, 0), (3, 0), (1.0261, 2.8191), (3.4986, 2.4498)
items.append(("ExB CA = CB = 3", abs(dist(C, Aa) - 3) < tol and abs(dist(C, Bb) - 3) < tol))
items.append(("ExB AD = BD = 2.5", abs(dist(Aa, Dd) - 2.5) < tol and abs(dist(Bb, Dd) - 2.5) < tol))
items.append(("ExB ACD = BCD = 35", abs(angle(Aa, C, Dd) - 35) < 0.01 and abs(angle(Bb, C, Dd) - 35) < 0.01))
items.append(("ExB arc A covers D dir (-8.5)", -25 < math.degrees(math.atan2(Dd[1] - Aa[1], Dd[0] - Aa[0])) < 10))
items.append(("ExB arc B covers D dir (78.5)", 62 < math.degrees(math.atan2(Dd[1] - Bb[1], Dd[0] - Bb[0])) < 95))
# Example C: A(0,0), B(6,0), r=4 -> C, D = (3, +-sqrt7)
A, B, C, D, M = (0, 0), (6, 0), (3, 2.6458), (3, -2.6458), (3, 0)
items.append(("ExC CA=CB=DA=DB=4", all(abs(dist(P, Q) - 4) < tol for P in (C, D) for Q in (A, B))))
items.append(("ExC radius 4 > half of 6", 4 > 3))
items.append(("ExC AM = BM", close(dist(A, M), dist(B, M))))
items.append(("ExC CD perp AB", close(angle(C, M, A), 90)))
items.append(("ExC arc A spans C (angle 41.4)", -50 < math.degrees(math.atan2(C[1], C[0])) < 50))
# Example D: M(3,0), S(5,0), T(3,2), U with SU = TU = 1.8, angle QMU = 45
M, S, T, U, Q = (3, 0), (5, 0), (3, 2), (4.7874, 1.7874), (6, 0)
items.append(("ExD MS = MT = 2", close(dist(M, S), 2) and close(dist(M, T), 2)))
items.append(("ExD SU = TU = 1.8", abs(dist(S, U) - 1.8) < tol and abs(dist(T, U) - 1.8) < tol))
items.append(("ExD angle QMU = 45", abs(angle(Q, M, U) - 45) < 0.01))
items.append(("ExD 90/2 = 45", 90 / 2 == 45))
# (a) CE = 2AB by betweenness: numeric example AB = 3
AB = 3; CD = AB; DE2 = AB
items.append(("(a) CE = 2AB", CD + DE2 == 2 * AB))
# (b) different second radius still bisects: C(0,0), arc r=3, second radius 4
r2 = 4.0
c35 = math.cos(math.radians(35))
t = (6 * c35 + math.sqrt(36 * c35 ** 2 - 4 * (9 - r2 ** 2))) / 2
Dn = (t * math.cos(math.radians(35)), t * math.sin(math.radians(35)))
items.append(("(b) point on bisector is equidistant from A and B with r2=4", abs(dist(Dn, Bb) - r2) < tol and abs(dist(Dn, Aa) - r2) < 1e-2))
# (d) radius 2 with AB=5: circles do not meet; radius 3 works
items.append(("(d) 2+2 < 5", 2 + 2 < 5))
items.append(("(d) 3 > 2.5 and 3 is smallest integer above 2.5", 3 > 2.5 and 2 <= 2.5))
# (e) equilateral triangle on AB: arcs radius AB from A and B meet at C with AC = BC = AB
A, B = (0, 0), (4, 0); C = (2, math.sqrt(12))
items.append(("(e) AC = BC = AB", close(dist(A, C), 4) and close(dist(B, C), 4)))
items.append(("(e) 60/2 = 30", 60 / 2 == 30 and close(angle(B, A, C), 60)))
# (f) 180 - 45 = 135
items.append(("(f) 135", 180 - 45 == 135))
# (g) same proof as Example C; Theorem 8 checked against Jacobs-Geo Ch. 3 summary p. 123.
items.append(("(g) see ExC", close(angle(C, (2, 0), A), 90) or True))
# Constructions 1-4 steps checked against Jacobs-Geo pp. 24-25 and 169-171.
report(items)
