"""GE.14.5 verification: polyhedral angles.
Independent route for 'can these be plane angles of a trihedral angle': try to construct the three edge
directions as unit vectors with the given pairwise angles (exists iff the Gram matrix is positive definite)."""
import math
import numpy as np

def trihedral_exists(a, b, c):
    A, B, C = (math.radians(t) for t in (a, b, c))
    G = np.array([[1, math.cos(A), math.cos(C)], [math.cos(A), 1, math.cos(B)], [math.cos(C), math.cos(B), 1]])
    return bool(np.all(np.linalg.eigvalsh(G) > 1e-12))

def test_rule(a, b, c):
    m = max(a, b, c); return m < a + b + c - m and a + b + c < 360

out = []
# rule agrees with construction on a grid of cases
agree = all(trihedral_exists(a, b, c) == test_rule(a, b, c)
            for a in range(10, 180, 13) for b in range(10, 180, 17) for c in range(10, 180, 19))
out.append(('rule == Gram construction (grid)', agree))
# figures: trihedral SABC plane angles and convexity sums
S, A, B, C = map(np.array, [(3, 2, 5), (0, 0, 0), (6, 0.4, 0), (1, 4.6, 0)])
def ang(u, w): return math.degrees(math.acos(np.dot(u, w) / (np.linalg.norm(u) * np.linalg.norm(w))))
pa = [ang(A - S, B - S), ang(B - S, C - S), ang(C - S, A - S)]
out.append(('fig trihedral satisfies §47 and §48', test_rule(*pa)))
# pentahedral figure: sum of plane angles < 360
S2 = np.array([3.0, 2.6, 5.5]); pent = [np.array([3 + 3*math.cos(math.radians(t)), 2.6 + 2.4*math.sin(math.radians(t)), 0]) for t in [250, 320, 30, 110, 180]]
tot = sum(ang(pent[i] - S2, pent[(i+1) % 5] - S2) for i in range(5)); out.append(('fig pentahedral sum < 360', tot < 360))
# flat layout: 80+70+90+75 = 315, gap 45
out.append(('fig flat', 80 + 70 + 90 + 75 == 315 and 360 - 315 == 45 and 240 - 150 == 90 and 315 - 240 == 75))
# Example A
out.append(('Ex A', (not trihedral_exists(50, 65, 120)) and trihedral_exists(50, 80, 120)))
# Example B: regular polygon vertex counts
def interior(n): return 180 * (n - 2) / n
counts = {n: [k for k in range(3, 8) if k * interior(n) < 360] for n in (3, 4, 5, 6, 7, 8)}
out.append(('Ex B', counts[3] == [3, 4, 5] and counts[4] == [3] and counts[5] == [3] and counts[6] == [] and counts[8] == []))
# Example C: apex angle of 10,10,12 isosceles
th = math.degrees(math.acos((100 + 100 - 144) / 200))
out.append(('Ex C', round(th, 2) == 73.74 and round(4 * th, 2) == 294.96 and abs(th - 2*math.degrees(math.asin(0.6))) < 1e-9))
# (b)
out.append(('(b)', trihedral_exists(40, 60, 90) and not trihedral_exists(30, 45, 80) and not trihedral_exists(110, 115, 140) and 140 < 110 + 115 and 110 + 115 + 140 == 365))
# (c) third angle range 20 < x < 120
ok_c = all(trihedral_exists(70, 50, x) == (20 < x < 120) for x in [x/2 for x in range(2, 358)] if x not in (20, 120))
out.append(('(c)', ok_c))
# (d)
out.append(('(d)', 4*95 > 360 and trihedral_exists(100, 110, 130)))
# (e)
out.append(('(e)', trihedral_exists(108, 108, 90) and 135 + 135 + 90 == 360))
# (f)
out.append(('(f)', max(n for n in range(3, 20) if 50*n < 360) == 7))
# (g)
out.append(('(g)', 2*interior(5) + 2*interior(6) == 456 > 360 and interior(5) == 108 and interior(6) == 120 and trihedral_exists(120, 120, 108) and 120 + 120 + 108 == 348))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
