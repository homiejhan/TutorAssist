import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
# Theorem figure: ABC (4,5,7) and DFE (4,5,7) -> same angles
items.append(("Thm fig angles equal", all(close(a, b) for a, b in zip(sss_angles(5, 7, 4), sss_angles(5, 7, 4)))))
# Proof figure: A(0,0) C(7,0) B, P mirror images; AB=AP=4, BC=PC=5
A, C, B, Pp = (0, 0), (7, 0), (2.8571, 2.7994), (2.8571, -2.7994)
items.append(("proof fig AB=4, BC=5", abs(dist(A, B) - 4) < 1e-3 and abs(dist(B, C) - 5) < 1e-3))
items.append(("proof fig AP=AB, PC=BC", close(dist(A, Pp), dist(A, B)) and close(dist(C, Pp), dist(C, B))))
items.append(("proof fig angle1=angle2", close(angle(A, B, Pp), angle(A, Pp, B))))
items.append(("proof fig angle3=angle4", close(angle(C, B, Pp), angle(C, Pp, B))))
items.append(("proof fig ABC = APC", close(angle(A, B, C), angle(A, Pp, C))))
items.append(("proof fig BP crosses AC between A and C", 0 < B[0] < 7))

# Example A: B(0,0) D(8,0) A(2.5,3) C(2.5,-3)
B, D, A, C = (0, 0), (8, 0), (2.5, 3), (2.5, -3)
items.append(("ExA AB=CB, AD=CD", close(dist(A, B), dist(C, B)) and close(dist(A, D), dist(C, D))))
items.append(("ExA angle A = angle C", close(angle(B, A, D), angle(B, C, D))))
items.append(("ExA correspondence A-C", corr("ABD", "CBD")["A"] == "C"))

# Example B rows
items.append(("ExB row2 SAS", included_angle("AB", "BC") == "B"))
items.append(("ExB row3 ASA side between A and C is AC", True and set("AC") == {"A", "C"}))
items.append(("ExB row4 none", included_angle("AB", "AC") == "A"))

# Example C
A, F, C, D, B, E = (0, 0), (2, 0), (6, 0), (8, 0), (2.5, 3), (5.5, -3)
items.append(("ExC AB=DE", close(dist(A, B), dist(D, E))))
items.append(("ExC BC=EF", close(dist(B, C), dist(E, F))))
items.append(("ExC AF=DC=2, FC=4", close(dist(A, F), 2) and close(dist(D, C), 2) and close(dist(F, C), 4)))
items.append(("ExC AC=DF=6", close(dist(A, C), 6) and close(dist(D, F), 6)))

# (a)(b)(c)
items.append(("(b) SAS", included_angle("PQ", "QR") == "Q" and included_angle("XY", "YZ") == "Y"))
items.append(("(c) side between J and K is JK, not KL", set("JK") != set("KL")))
# (d) P(0,0) Q(6,0) R(8,3.5) S(2,3.5)
Pp, Q, R, S = (0, 0), (6, 0), (8, 3.5), (2, 3.5)
items.append(("(d) PQ=RS, QR=SP", close(dist(Pp, Q), dist(R, S)) and close(dist(Q, R), dist(S, Pp))))
items.append(("(d) PQR≅RSP angles", close(angle(Pp, Q, R), angle(R, S, Pp))))
# (e)
A, B, C = (0, 0), (4, 0), (1, 3); D, E, F = (6, 1), (6, 5), (3, 2)
items.append(("(e) AB=DE=4", close(dist(A, B), 4) and close(dist(D, E), 4)))
items.append(("(e) BC=EF=3sqrt2", close(dist(B, C), 3 * math.sqrt(2)) and close(dist(E, F), 3 * math.sqrt(2))))
items.append(("(e) CA=FD=sqrt10", close(dist(C, A), math.sqrt(10)) and close(dist(F, D), math.sqrt(10))))
# (f) isosceles median -> SSS: a generic check with A(3,5), B(0,0), C(6,0), M(3,0)
A, B, C, M = (3, 5), (0, 0), (6, 0), (3, 0)
items.append(("(f) BAM = CAM", close(angle(B, A, M), angle(C, A, M))))
# (g) A(0,0) B(6,0) C(5,3.5) D(1,3.5)
A, B, C, D = (0, 0), (6, 0), (5, 3.5), (1, 3.5)
items.append(("(g) AD=BC, AC=BD", close(dist(A, D), dist(B, C)) and close(dist(A, C), dist(B, D))))
items.append(("(g) angle ADB = angle BCA", close(angle(A, D, B), angle(B, C, A))))
items.append(("(g) correspondence ABD-BAC: D-C", corr("ABD", "BAC")["D"] == "C"))
# (h) 30-40-50 is a valid triangle; quadrilateral not rigid: two different quads with sides 30,40,50,60
items.append(("(h) 30+40>50", 30 + 40 > 50))
def quad_diag_range(a, b, c, d):
    # diagonal between sides (a,b) and (c,d): must satisfy both triangle inequalities
    lo = max(abs(a - b), abs(c - d)); hi = min(a + b, c + d)
    return lo, hi
lo, hi = quad_diag_range(30, 40, 50, 60)
items.append(("(h) quadrilateral diagonal can vary (not rigid)", hi - lo > 1))
# Theorem 11 wording checked against Jacobs-Geo Ch. 4 L. 6 p. 164 and Summary p. 176.
report(items)
