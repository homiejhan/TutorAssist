# GE.15.10 checks: angle-sum enumeration, counts, and symmetry groups by brute force over the
# 48 signed permutation matrices (every solid below is placed so its symmetries are among them).
import itertools, math
import numpy as np
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from proj import platonic
from fractions import Fraction as Fr

# (1) only five: regular p-gons, q >= 3 at a vertex, angle sum < 360
cases = [(p, q) for p in range(3, 13) for q in range(3, 13) if q*Fr(180*(p - 2), p) < 360]
print('five cases', sorted(cases) == [(3, 3), (3, 4), (3, 5), (4, 3), (5, 3)])
print('hexagons flat', 3*Fr(180*4, 6) == 360, 'six triangles flat', 6*60 == 360)
# (2) counts from p, q, F and from the actual hulls
table = {'tetrahedron': (3, 3, 4), 'cube': (4, 3, 6), 'octahedron': (3, 4, 8), 'dodecahedron': (5, 3, 12), 'icosahedron': (3, 5, 20)}
expect = {'tetrahedron': (4, 6), 'cube': (8, 12), 'octahedron': (6, 12), 'dodecahedron': (20, 30), 'icosahedron': (12, 30)}
for nm, (p, q, F) in table.items():
    P, faces = platonic(nm)
    E = len({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in faces for i in range(len(f))})
    V = len(P)
    print(nm, (p*F//q, p*F//2) == expect[nm] == (V, E), len(faces) == F, V - E + F == 2)

mats = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        M = np.zeros((3, 3))
        for i in range(3): M[i, perm[i]] = signs[i]
        mats.append(M)
def sym_group(pts):
    S = {tuple(np.round(p, 6)) for p in pts}
    return [M for M in mats if {tuple(np.round(M @ np.array(p), 6)) for p in pts} == S]
def classify(G):
    rots = [M for M in G if round(np.linalg.det(M)) == 1]
    refl = [M for M in G if round(np.linalg.det(M)) == -1 and round(np.trace(M)) == 1]
    center = any(np.allclose(M, -np.eye(3)) for M in G)
    orders = {}
    for M in rots:
        if np.allclose(M, np.eye(3)): continue
        ang = math.degrees(math.acos(max(-1, min(1, (np.trace(M) - 1)/2))))
        w, v = np.linalg.eig(M); ax = np.real(v[:, np.argmin(abs(w - 1))]); ax = ax/np.linalg.norm(ax)
        ax = np.round(ax, 4)
        nz = [t for t in ax if abs(t) > 1e-3]
        if nz[0] < 0: ax = -ax
        orders.setdefault(tuple(np.round(ax, 4)), set()).add(round(ang))
    axis_orders = sorted(round(360/min(a)) for a in orders.values())
    return len(rots), len(refl), center, axis_orders
cubeP = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
r, pl, c, ax = classify(sym_group(cubeP))
print('cube', r == 24, pl == 9, c, ax.count(4) == 3 and ax.count(3) == 4 and ax.count(2) == 6, 3*3 + 4*2 + 6*1 == 23)
tet = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
r, pl, c, ax = classify(sym_group(tet))
print('(f) tetrahedron', r == 12, pl == 6, c is False, ax.count(3) == 4 and ax.count(2) == 3, 1 + 4*2 + 3 == 12)
box = [(x, y, z) for x in (-1, 1) for y in (-1.5, 1.5) for z in (-2, 2)]
r, pl, c, ax = classify(sym_group(box))
print('(e) box', r == 4, pl == 3, c, ax == [2, 2, 2])
pyr = [(1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0), (0, 0, 1.7)]
G = [M for M in sym_group(pyr)]
r, pl, c, ax = classify(G)
print('C pyramid', r == 4, pl == 4, c is False, ax == [4])
# (h) central symmetry of each Platonic solid
for nm in table:
    P, _ = platonic(nm)
    cen = np.mean(np.array(P), axis=0)
    S = {tuple(np.round(np.array(p) - cen, 5)) for p in P}
    print('(h)', nm, ({tuple(np.round(-(np.array(p) - cen), 5)) for p in P} == S) == (nm != 'tetrahedron'))
# (d) triangular bipyramid
print('(d)', 3 + 3 == 6, 6 + 6 - 3 == 9, 4 + 4 - 3 == 5, 5 - 9 + 6 == 2)
# (c) heptagon angle
print('(c)', round(180*5/7, 1) == 128.6, round(3*180*5/7, 1) == 385.7)
# (g) octahedron at face centers of cube edge 2 (cube [0,2]^3)
cen = [(1, 1, 0), (1, 1, 2), (1, 0, 1), (1, 2, 1), (0, 1, 1), (2, 1, 1)]
d = math.dist((1, 1, 0), (1, 0, 1))
print('(g)', math.isclose(d, math.sqrt(2)), Fr(2)*Fr(1, 3)*2*1 == Fr(4, 3), Fr(4, 3)/8 == Fr(1, 6))
# Example D: tetrahedron/edges at A make equal angles with diagonal AG
AG = np.array([1, 1, 1])/math.sqrt(3)
print('D equal angles', all(math.isclose(float(np.dot(AG, e)), 1/math.sqrt(3)) for e in np.eye(3)), 6*4 == 24)
print('B', 20*3//2 == 30, 20*3//5 == 12, 12 - 30 + 20 == 2)
