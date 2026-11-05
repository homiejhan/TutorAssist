import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
# Theorem 13 figure: C(0,0) B(7,0) A(2,3.4641) D(4,0): CA = CD = 4 < CB = 7, angle CAB > angle B
C, B, A, D = (0, 0), (7, 0), (2, 3.4641), (4, 0)
items.append(("T13 fig CA = CD = 4", abs(dist(C, A) - 4) < 1e-3 and close(dist(C, D), 4)))
items.append(("T13 fig angle 1 = angle 2", abs(angle(C, A, D) - angle(C, D, A)) < 1e-3))
items.append(("T13 fig CAB > 1 > ... > B", angle(C, A, B) > angle(C, A, D) and angle(C, D, A) > angle(A, B, C)))
# Perpendicular figure: P(0,3.5), X(0,0), Y(5,0)
P, X, Y = (0, 3.5), (0, 0), (5, 0)
items.append(("perp PY > PX", dist(P, Y) > dist(P, X)))
items.append(("ExC PY ~ 6.1", abs(dist(P, Y) - 6.1) < 0.01))
items.append(("ExC angle PXY = 90 > PYX", close(angle(P, X, Y), 90) and angle(P, Y, X) < 90))

# Example A: AB=9, BC=5, AC=7
a_, b_, c_ = sss_angles(5, 7, 9)   # a=BC, b=CA, c=AB
items.append(("ExA order A<B<C", a_ < b_ < c_))
items.append(("ExA ~34, 51, 96", abs(a_ - 34) < 0.5 and abs(b_ - 51) < 0.5 and abs(c_ - 96) < 0.5))
# Example B: J=38, K=84, L=58 with JK=6 -> law of sines
k = 6 / math.sin(math.radians(58))
KL, JL = k * math.sin(math.radians(38)), k * math.sin(math.radians(84))
items.append(("ExB angles sum", 38 + 84 + 58 == 180))
items.append(("ExB KL < JK < JL", KL < 6 < JL))
items.append(("ExB KL ~4.4, JL ~7.0", abs(KL - 4.36) < 0.01 and abs(JL - 7.04) < 0.01))
# Example D: B(0,0) C(6,0) A(3,4) D(9,0)
B, C, A, D = (0, 0), (6, 0), (3, 4), (9, 0)
items.append(("ExD AB = AC = 5", close(dist(A, B), 5) and close(dist(A, C), 5)))
items.append(("ExD ACD > ACB > ADC", angle(A, C, D) > angle(A, C, B) > angle(A, D, C)))
items.append(("ExD AD ~ 7.2 > AC", abs(dist(A, D) - 7.21) < 0.01))

# (a) DE=11, EF=6, DF=8: angle D opp EF=6, E opp DF=8, F opp DE=11
aD, aE, aF = sss_angles(6, 8, 11)
items.append(("(a) D < E < F", aD < aE < aF))
# (b) X=64, Y=71, Z=45 -> XY (opp Z) < YZ (opp X) < XZ (opp Y)
items.append(("(b) sum 180 and order", 64 + 71 + 45 == 180 and math.sin(math.radians(45)) < math.sin(math.radians(64)) < math.sin(math.radians(71))))
# (c) x=4: AB=9, BC=11, AC=10
AB, BC, AC = 2 * 4 + 1, 4 + 7, 3 * 4 - 2
aA, aB, aC = sss_angles(BC, AC, AB)
items.append(("(c) sides 9, 11, 10", (AB, BC, AC) == (9, 11, 10)))
items.append(("(c) C < B < A", aC < aB < aA))
# (d) right angle largest: other two < 90
items.append(("(d) acute angles of 3-4-5 < 90", all(t < 90 for t in sss_angles(3, 4, 5)[:2])))
# (e) figure coordinates and orders
B, D, A, C = (0, 0), (6, 0), (2.4456, 4.2359), (3.2885, -4.6965)
items.append(("(e) angles ABD=60, ADB=50, DAB=70", abs(angle(A, B, D) - 60) < 0.01 and abs(angle(A, D, B) - 50) < 0.01 and abs(angle(D, A, B) - 70) < 0.01))
items.append(("(e) angles DBC=55, BDC=60, BCD=65", abs(angle(D, B, C) - 55) < 0.01 and abs(angle(B, D, C) - 60) < 0.01 and abs(angle(B, C, D) - 65) < 0.01))
segs = {"AB": dist(A, B), "AD": dist(A, D), "BD": dist(B, D), "BC": dist(B, C), "CD": dist(C, D)}
items.append(("(e) BD longest", max(segs, key=segs.get) == "BD"))
items.append(("(e) AB<AD<BD and CD<BC<BD", segs["AB"] < segs["AD"] < segs["BD"] and segs["CD"] < segs["BC"] < segs["BD"]))
# (f) A(1.8,3.6) B(0,0) C(7,0) D(2.7223,0): AD bisects, AB > BD
A, B, C, D = (1.8, 3.6), (0, 0), (7, 0), (2.7223, 0)
items.append(("(f) AD bisects BAC", abs(angle(B, A, D) - angle(D, A, C)) < 1e-3))
items.append(("(f) ADB > BAD and AB > BD", angle(A, D, B) > angle(B, A, D) and dist(A, B) > dist(B, D)))
# (g) PY > 12 for any Y != X
items.append(("(g) sqrt(12^2 + t^2) > 12", all(math.hypot(12, t) > 12 for t in (0.1, 1, 5, 20))))
# Theorems 13/14 wording checked against Jacobs-Geo Ch. 5 L. 3 pp. 196 and Summary p. 206;
# hypotenuse statement against Gelfand-Trig p. 51.
report(items)
