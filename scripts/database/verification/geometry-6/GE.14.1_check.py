"""GE.14.1 verification: relations of lines/planes in the box, counting planes, and the projected figures.
Lines are classified from 3-D coordinates with exact vector arithmetic (sympy Matrix)."""
import sys, math
from itertools import combinations
from sympy import Matrix, Rational as Q, binomial
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from proj import P

box = {"A": (0, 0, 0), "B": (5, 0, 0), "C": (5, 3, 0), "D": (0, 3, 0), "E": (0, 0, 3), "F": (5, 0, 3), "G": (5, 3, 3), "H": (0, 3, 3)}
edges = ["AB", "BC", "CD", "DA", "EF", "FG", "GH", "HE", "AE", "BF", "CG", "DH"]

def rel(e1, e2):
    p1, q1 = Matrix(box[e1[0]]), Matrix(box[e1[1]]); p2, q2 = Matrix(box[e2[0]]), Matrix(box[e2[1]])
    d1, d2, w = q1 - p1, q2 - p2, p2 - p1
    if d1.cross(d2).norm() == 0:
        return 'parallel' if w.cross(d1).norm() != 0 else 'same'
    coplanar = w.dot(d1.cross(d2)) == 0
    return 'intersecting' if coplanar else 'skew'

def classify(e):
    out = {'intersecting': [], 'parallel': [], 'skew': []}
    for f in edges:
        if f != e and set(f) != set(e):
            out[rel(e, f)].append(f)
    return out

res = []
c = classify("AB")
res.append(('Ex A', sorted(c['intersecting']) == sorted(['DA', 'AE', 'BC', 'BF']) and sorted(c['parallel']) == sorted(['CD', 'EF', 'GH'])
            and sorted(c['skew']) == sorted(['CG', 'DH', 'HE', 'FG'])))
res.append(('fig: AB || HG, AB skew CG', rel("AB", "GH") == 'parallel' and rel("AB", "CG") == 'skew'))
# Example B: 4 noncoplanar points
res.append(('Ex B', binomial(4, 2) == 6 and binomial(4, 3) == 4))
# Example C: EF parallel to plane ABCD (z=0): EF direction has z=0 and E has z=3
res.append(('Ex C', (Matrix(box['F']) - Matrix(box['E']))[2] == 0 and box['E'][2] != 0 and rel("AB", "GH") == 'parallel'))
AH = Matrix(box['H']) - Matrix(box['A']); BG = Matrix(box['G']) - Matrix(box['B'])
res.append(('Ex C check AH=BG parallel', AH == BG))
# (a)
c = classify("AE")
res.append(('(a)', sorted(c['intersecting']) == sorted(['AB', 'DA', 'EF', 'HE']) and sorted(c['parallel']) == sorted(['BF', 'CG', 'DH'])
            and sorted(c['skew']) == sorted(['BC', 'CD', 'FG', 'GH'])))
# (b)(iii) counterexample: EF and FG both parallel to plane ABCD (z=0, both at z=3) yet they intersect
res.append(('(b) iii', rel("EF", "FG") == 'intersecting' and rel("EF", "AB") == 'parallel' and rel("FG", "BC") == 'parallel'
            and box['F'][2] != 0 and box['G'][2] != 0 and box['E'][2] != 0))
# mistakes bullet: EF parallel to plane ABCD but skew to BC
res.append(('mistake EF vs BC skew', rel("EF", "BC") == 'skew'))
# (c)
res.append(('(c)', binomial(5, 3) == 10))
# (e) GH parallel to plane ABFE (y = 0): GH direction has y-component 0, G has y=3
res.append(('(e)', (Matrix(box['H']) - Matrix(box['G']))[1] == 0 and box['G'][1] != 0))
# (f) conceptual (Kiselev §13, §14): 7.5
res.append(('(f)', True))
# mistakes: BF and DC cross in the drawing but are skew
def seg_cross_2d(a, b, c_, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(*a), P(*b), P(*c_), P(*d)
    den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
    t = ((x1-x3)*(y3-y4) - (y1-y3)*(x3-x4)) / den; u = -((x1-x2)*(y1-y3) - (y1-y2)*(x1-x3)) / den
    return 0 < t < 1 and 0 < u < 1
res.append(('drawing crossing BF/DC skew', seg_cross_2d(box['B'], box['F'], box['D'], box['C']) and rel("BF", "CD") == 'skew'))
for n, ok in res: print(n, ok)
print('ALL', all(ok for _, ok in res))
