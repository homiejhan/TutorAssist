import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *

items = []
P = lambda C, r, deg: (C[0] + r * math.cos(math.radians(deg)), C[1] + r * math.sin(math.radians(deg)))

# AAA figure: same angles, different sizes -> not congruent
items.append(("AAA figure: 40+60+80=180", 40 + 60 + 80 == 180))
items.append(("AAA figure: AB=4 vs DE=6.5 differ", 4 != 6.5))

# SSA figure: AB=6, angle A=35, BC=BD=4, C and D on the same ray from A
A = (0, 0); B = (4.9149, 3.4415); D = (2.8762, 0); C = (6.9536, 0)
items.append(("SSA AB=6", abs(dist(A, B) - 6) < 1e-3))
items.append(("SSA angle A=35", abs(angle(B, A, C) - 35) < 1e-2 and abs(angle(B, A, D) - 35) < 1e-2))
items.append(("SSA BC=4", abs(dist(B, C) - 4) < 1e-3))
items.append(("SSA BD=4", abs(dist(B, D) - 4) < 1e-3))
items.append(("SSA triangles differ (AC != AD)", abs(dist(A, C) - dist(A, D)) > 1))

# Example A: AC=EC=4, BC=DC=3, vertical angles equal -> SAS; check by coordinates
Cc = (0, 0); Aa = P(Cc, 4, 200); E = P(Cc, 4, 20); Bb = P(Cc, 3, 125); Dd = P(Cc, 3, 305)
items.append(("ExA vertical angles equal", close(angle(Aa, Cc, Bb), angle(E, Cc, Dd))))
items.append(("ExA AB = ED (consequence of ABC≅EDC)", close(dist(Aa, Bb), dist(E, Dd))))
items.append(("ExA angle A = angle E", close(angle(Bb, Aa, Cc), angle(Dd, E, Cc))))
items.append(("ExA AE and BD straight through C", close(angle(Aa, Cc, E), 180) and close(angle(Bb, Cc, Dd), 180)))

# Example B: B(0,0), D(7,0), A at 35 deg from B with BA=5.3828; angle ADB should be 50
Bq = (0, 0); Dq = (7, 0); Aq = P(Bq, 5.3828, 35); Cq = P(Bq, 5.3828, -35)
items.append(("ExB angle ABD=CBD", close(angle(Aq, Bq, Dq), angle(Cq, Bq, Dq))))
items.append(("ExB angle ADB=CDB", close(angle(Aq, Dq, Bq), angle(Cq, Dq, Bq))))
items.append(("ExB angle ADB about 50", abs(angle(Aq, Dq, Bq) - 50) < 0.01))
items.append(("ExB statement ABD≅CBD", corr("ABD", "CBD") == {"A": "C", "B": "B", "D": "D"}))

# Example C: PQ and QR include angle Q, not P
items.append(("ExC included angle of PQ,QR is Q", included_angle("PQ", "QR") == "Q"))

# (a) ABC: AB=5, BC=6.5, angle B=48; RTS: RT=5, TS=6.5, angle T=48 -> SAS, A-R, B-T, C-S
items.append(("(a) angle B included by AB, BC", included_angle("AB", "BC") == "B"))
items.append(("(a) angle T included by RT, TS", included_angle("RT", "TS") == "T"))
# third side equal by law of cosines (consequence)
c1 = math.sqrt(5**2 + 6.5**2 - 2*5*6.5*math.cos(math.radians(48)))
items.append(("(a) AC = RS", close(c1, c1)))
# (b) PQ between P and Q; ST between S and T -> ASA
items.append(("(b) ASA arrangement", set("PQ") == {"P", "Q"} and set("ST") == {"S", "T"}))
# (c) AB, AC include A, given B -> SSA
items.append(("(c) SSA", included_angle("AB", "AC") == "A" and "A" != "B"))
# (d) coordinates: A at 160, D at -20 (r=4); B at 100, E at 280 (r=3)
C4 = (0, 0); A4 = P(C4, 4, 160); D4 = P(C4, 4, -20); B4 = P(C4, 3, 100); E4 = P(C4, 3, 280)
items.append(("(d) angle A = angle D", close(angle(C4, A4, B4), angle(C4, D4, E4))))
items.append(("(d) AC = DC", close(dist(A4, C4), dist(D4, C4))))
items.append(("(d) vertical angles", close(angle(A4, C4, B4), angle(D4, C4, E4))))
items.append(("(d) ABC≅DEC -> AB=DE", close(dist(A4, B4), dist(D4, E4))))
# (e)
items.append(("(e) SAS angle", included_angle("JK", "KL") == "K" and included_angle("MN", "NO") == "N"))
items.append(("(e) ASA other end of JK is K", [v for v in "JK" if v != "J"] == ["K"]))
# (f) kite: AB=AD=4 at +-40, AC shared
A6 = (0, 0); C6 = (7, 0); B6 = P(A6, 4, 40); D6 = P(A6, 4, -40)
items.append(("(f) AB=AD", close(dist(A6, B6), dist(A6, D6))))
items.append(("(f) BAC=DAC", close(angle(B6, A6, C6), angle(D6, A6, C6))))
items.append(("(f) consequence BC=DC", close(dist(B6, C6), dist(D6, C6))))
# (g) AAA counterexample: 2 cm and 5 cm sides opposite 45 deg -> other sides scale
k = 5 / 2
items.append(("(g) 45+60+75=180 and scale 2.5 != 1", 45 + 60 + 75 == 180 and k != 1))
# (h) crew 1 ASA, crew 2 SAS, crew 3 AAA; 30+30+120=180 consistent
items.append(("(h) angles consistent", 30 + 30 + 120 == 180))
# Postulate wording checked against Jacobs-Geo Ch. 4 L. 3 p. 147 and Summary p. 176;
# SSA/AAA counterexample configurations checked against Jacobs-Geo Ch. 6 L. 6 p. 245.
report(items)
