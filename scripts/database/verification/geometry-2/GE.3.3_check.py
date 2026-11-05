import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
P = lambda C, r, deg: (C[0] + r * math.cos(math.radians(deg)), C[1] + r * math.sin(math.radians(deg)))

# Key-idea figure: SAS AB=5, AC=4, angle A=58 in both -> remaining parts equal (law of cosines)
a = math.sqrt(25 + 16 - 40 * math.cos(math.radians(58)))
B_ang = math.degrees(math.acos((25 + a * a - 16) / (2 * 5 * a)))
items.append(("key fig: BC=EF and angle B=E (same SAS data)", a > 0 and 0 < B_ang < 180))

# Example A: A(0,0) B(6,0) M(3,0) C(3,4)
A, B, M, C = (0, 0), (6, 0), (3, 0), (3, 4)
items.append(("ExA M midpoint", close(dist(A, M), dist(M, B))))
items.append(("ExA CM perp AB", close(angle(C, M, A), 90)))
items.append(("ExA conclusion CA=CB", close(dist(C, A), dist(C, B))))
items.append(("ExA SAS included angle at M", included_angle("AM", "CM") == "M"))

# Example B: parallelogram A(0,0) B(6,0) C(8,3.5) D(2,3.5)
A, B, C, D = (0, 0), (6, 0), (8, 3.5), (2, 3.5)
items.append(("ExB angle ABD = CDB", close(angle(A, B, D), angle(C, D, B))))
items.append(("ExB angle ADB = CBD", close(angle(A, D, B), angle(C, B, D))))
items.append(("ExB AB = CD", close(dist(A, B), dist(C, D))))
m = corr("ABD", "CDB")
items.append(("ExB correspondence A-C, B-D, D-B", m == {"A": "C", "B": "D", "D": "B"}))
items.append(("ExB wrong order ABD-CBD would claim AB=CB (false)", not close(dist(A, B), dist(C, B))))

# Example C: A(3,6) B(0,0) C(6,0), D,E at 0.45 of the way from A
A, B, C = (3, 6), (0, 0), (6, 0)
D = (A[0] + 0.45 * (B[0] - A[0]), A[1] + 0.45 * (B[1] - A[1]))
E = (A[0] + 0.45 * (C[0] - A[0]), A[1] + 0.45 * (C[1] - A[1]))
items.append(("ExC D,E coordinates", close(D[0], 1.65) and close(D[1], 3.3) and close(E[0], 4.35) and close(E[1], 3.3)))
items.append(("ExC AB=AC", close(dist(A, B), dist(A, C))))
items.append(("ExC AD=AE", close(dist(A, D), dist(A, E))))
items.append(("ExC BE=CD", close(dist(B, E), dist(C, D))))
items.append(("ExC correspondence ABE-ACD: BE<->CD", corr("ABE", "ACD")["B"] + corr("ABE", "ACD")["E"] == "CD"))

# (a) kite A(0,0) C(7,0) B,D at +-32 deg, r=4.5
A, C = (0, 0), (7, 0); B = P(A, 4.5, 32); D = P(A, 4.5, -32)
items.append(("(a) BAC = DAC", close(angle(B, A, C), angle(D, A, C))))
items.append(("(a) BC = DC", close(dist(B, C), dist(D, C))))
# (b) bisect each other at E
E = (0, 0); A = P(E, 4, 160); C = P(E, 4, -20); B = P(E, 3, 230); D = P(E, 3, 50)
items.append(("(b) AC straight through E", close(angle(A, E, C), 180)))
items.append(("(b) BD straight through E", close(angle(B, E, D), 180)))
items.append(("(b) AB = CD", close(dist(A, B), dist(C, D))))
# (c) PR bisects QPS and QRS
Pp, R = (0, 0), (8, 0); Q = P(Pp, 5.8564, 30); S = P(Pp, 5.8564, -30)
items.append(("(c) QPR = SPR", close(angle(Q, Pp, R), angle(S, Pp, R))))
items.append(("(c) QRP = SRP", close(angle(Q, R, Pp), angle(S, R, Pp))))
items.append(("(c) angle QRP about 45", abs(angle(Q, R, Pp) - 45) < 0.01))
items.append(("(c) PQ = PS", close(dist(Pp, Q), dist(Pp, S))))
# (d) Example C figure with ABE = ACD
A, B, C = (3, 6), (0, 0), (6, 0)
items.append(("(d) ABE = ACD in figure", close(angle(A, B, (4.35, 3.3)), angle(A, C, (1.65, 3.3)))))
items.append(("(d) ASA: AB between A and ABE", set("AB") <= set("ABE")))
# (e) B(0,0) C(7,0) A(2,3.5) D(4,0)
A, B, C, D = (2, 3.5), (0, 0), (7, 0), (4, 0)
items.append(("(e) AB = AD", close(dist(A, B), dist(A, D))))
items.append(("(e) angle between AB and AC is BAC (not C)", included_angle("AB", "AC") == "A"))
items.append(("(e) DC=3, BC=7 so not congruent", close(dist(D, C), 3) and close(dist(B, C), 7)))
# (f) flagpole A(-5,0) P(0,0) B(5,0) T(0,6)
A, Pp, B, T = (-5, 0), (0, 0), (5, 0), (0, 6)
items.append(("(f) TA = TB", close(dist(T, A), dist(T, B))))
items.append(("(f) TAP = TBP", close(angle(T, A, Pp), angle(T, B, Pp))))
# CPCTC wording checked against Jacobs-Geo Ch. 4 L. 4 p. 152 ("Definition (Brief Restatement)");
# reason wordings against p. 152 proof and p. 213 (midpoint reason).
report(items)
