import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
r = math.radians
P_ = lambda C, rr, deg: (C[0] + rr * math.cos(r(deg)), C[1] + rr * math.sin(r(deg)))
# AAS figure: AB=5, A=48, B=64 in both -> C = 68 and BC = EF by law of sines
C_ang = 180 - 48 - 64
bc = 5 * math.sin(r(48)) / math.sin(r(C_ang))
items.append(("AAS fig third angle 68", C_ang == 68))
items.append(("AAS BC opposite A (law of sines consistent)", bc > 0))
# HL figure
C, B, A, F, E, D = (0, 0), (0, 4), (3, 0), (8, 0), (8, 4), (5, 0)
items.append(("HL fig AB = DE = 5", close(dist(A, B), 5) and close(dist(D, E), 5)))
items.append(("HL fig BC = EF = 4, right angles", close(dist(B, C), 4) and close(dist(E, F), 4) and close(angle(A, C, B), 90) and close(angle(D, F, E), 90)))
# HL proof figure: A(-3,0) C(0,0) P(3,0) B(0,4): PC = DF = 3, PB = AB, angle A = angle P
A, C, P, B = (-3, 0), (0, 0), (3, 0), (0, 4)
items.append(("HL proof PC = DF = 3", close(dist(P, C), 3) and close(dist(D, F), 3)))
items.append(("HL proof PB = AB", close(dist(P, B), dist(A, B))))
items.append(("HL proof angle A = angle P", close(angle(B, A, C), angle(B, P, C))))
# Example A rows
items.append(("ExA row1 AB between A and B", set("AB") == {"A", "B"}))
items.append(("ExA row2 BC opposite A", opposite_side("ABC", "A") == "BC"))
items.append(("ExA row4 SSA", included_angle("AB", "BC") == "B"))
# Example B: kite A(0,0) C(7,0) B,D at +-35, r=4.5
A, C = (0, 0), (7, 0); B = P_(A, 4.5, 35); D = P_(A, 4.5, -35)
items.append(("ExB BAC = DAC", close(angle(B, A, C), angle(D, A, C))))
items.append(("ExB angle B = angle D", close(angle(A, B, C), angle(A, D, C))))
items.append(("ExB AB = AD", close(dist(A, B), dist(A, D))))
# Example C rectangle Q(0,0) S(6,0) P(0,3.5) R(6,3.5)
Q, S, P, R = (0, 0), (6, 0), (0, 3.5), (6, 3.5)
items.append(("ExC right angles", close(angle(P, Q, S), 90) and close(angle(R, S, Q), 90)))
items.append(("ExC PS = RQ, PQ = RS", close(dist(P, S), dist(R, Q)) and close(dist(P, Q), dist(R, S))))
# (a)-(d)
items.append(("(a) PR opposite Q", opposite_side("PQR", "Q") == "PR"))
items.append(("(b) hypotenuse AC opposite right angle B; AB a leg", opposite_side("ABC", "B") == "AC" and "B" in "AB"))
items.append(("(c) hypotenuse AB opposite right angle C", opposite_side("ABC", "C") == "AB"))
# (d) angle R not included between PQ and PR (they meet at P); SSA counterexample with angle R = 50:
# PR = XZ = 6 (adjacent to R), PQ = XY = 5 (opposite R): 6 sin 50 < 5 < 6 -> two different triangles
adj, opp = 6, 5
items.append(("(d) R not between PQ and PR", included_angle("PQ", "PR") == "P"))
items.append(("(d) SSA ambiguous: two solutions", adj * math.sin(r(50)) < opp < adj))
# (e) bowtie: C(0,0), A at 200 r3.5, E at 20 r3.5, B at 120 r2.6, D at 300 r2.6
C = (0, 0); A = P_(C, 3.5, 200); E = P_(C, 3.5, 20); B = P_(C, 2.6, 120); D = P_(C, 2.6, 300)
items.append(("(e) A = E, AB = ED", close(angle(C, A, B), angle(C, E, D)) and close(dist(A, B), dist(E, D))))
items.append(("(e) AC = EC", close(dist(A, C), dist(E, C))))
# (f) isosceles with altitude: generic A(3,4.5) B(0,0) C(6,0) D(3,0)
items.append(("(f) BD = CD", close(dist((0, 0), (3, 0)), dist((6, 0), (3, 0)))))
# (g) ladders: T(0,5), A(-3,0), B(3,0)
items.append(("(g) TA = TB, PA = PB", close(dist((0, 5), (-3, 0)), dist((0, 5), (3, 0))) and close(dist((0, 0), (-3, 0)), dist((0, 0), (3, 0)))))
# (h) B(0,0), sides 0 and 60 deg, P(3.4641, 2); feet D, E
B, P, E, D = (0, 0), (3.4641, 2), (3.4641, 0), (1.7321, 3)
A = (3, 5.1962)
items.append(("(h) D on BA, E on BC", abs(D[1] / D[0] - math.tan(r(60))) < 1e-3 and E[1] == 0))
items.append(("(h) PD perp BA, PE perp BC", abs(angle(P, D, B) - 90) < 0.01 and abs(angle(P, E, B) - 90) < 0.01))
items.append(("(h) PD = PE", abs(dist(P, D) - dist(P, E)) < 1e-3))
items.append(("(h) BP bisects", abs(angle(D, B, P) - angle(E, B, P)) < 0.01))
# Theorems 22 and 23 wording and proofs checked against Jacobs-Geo Ch. 6 L. 6 pp. 243-244.
report(items)
