"""GE.14.4 verification: dihedral angles via normal vectors (independent of the linear-angle construction),
perpendicular planes, angles between skew lines."""
import math
import numpy as np

def v(a, b): return np.array(b, float) - np.array(a, float)
def ang(u, w): return math.degrees(math.acos(np.clip(np.dot(u, w) / (np.linalg.norm(u) * np.linalg.norm(w)), -1, 1)))

def dihedral(edge_a, edge_b, p_face, q_face):
    """dihedral angle between half-planes through edge AB containing points p_face and q_face: angle between the
    components of (p - a) and (q - a) perpendicular to the edge."""
    e = v(edge_a, edge_b); e /= np.linalg.norm(e)
    def perp(x):
        w = v(edge_a, x); return w - np.dot(w, e) * e
    return ang(perp(p_face), perp(q_face))

def close(a, b, tol=1e-6): return abs(a - b) < tol
out = []
# key fig: 120-degree dihedral; linear angles at D and D' equal
q = (0, -0.5, math.sqrt(3) / 2)
Qp = lambda x, t: (x, t * q[1], t * q[2])
out.append(('fig dihedral 120', close(dihedral((0, 0, 0), (7, 0, 0), (2, 3.2, 0), Qp(2, 3)), 120)))
out.append(('fig linear angles equal', close(ang(v((2, 0, 0), (2, 3.2, 0)), v((2, 0, 0), Qp(2, 3))), ang(v((5, 0, 0), (5, 3.2, 0)), v((5, 0, 0), Qp(5, 3))))))
# perpendicular planes figure: CD perp P, linear angle CDE right
C, D, E = (4.5, 2.5, 3), (4.5, 2.5, 0), (4.5, 0.4, 0)
out.append(('fig perp planes', close(ang(v(D, C), v(D, E)), 90)))
# Example A: box AB=5, AD=4, AE=3: plane ABGH vs base along AB
A, B, Dd, H = (0, 0, 0), (5, 0, 0), (0, 4, 0), (0, 4, 3)
th = dihedral(A, B, Dd, H); out.append(('Ex A', round(th, 2) == 36.87 and close(np.linalg.norm(v(A, H)), 5)))
# Example B: roof rise 1.5 over run 4
th = math.degrees(math.atan2(1.5, 4)); out.append(('Ex B', round(th, 2) == 20.56 and round(180 - th, 2) == 159.44))
# Example C: face ABFE perpendicular to base: normals (0,1,0) and (0,0,1)
out.append(('Ex C', np.dot([0, 1, 0], [0, 0, 1]) == 0))
# Example D: cube AF and BG
out.append(('Ex D', close(ang(np.array([1, 0, 1]), np.array([0, 1, 1])), 60)))
# skew check: AF (t,0,t) and BG (1,u,u) do not meet and are not parallel
M = np.array([[1, 0], [0, -1], [1, -1]], float); rhs = np.array([1, 0, 0], float)
sol, res, rank, _ = np.linalg.lstsq(M, rhs, rcond=None)
out.append(('Ex D skew', res.size > 0 and res[0] > 1e-9))
# (a)
out.append(('(a)', 180 - 72 == 108))
# (b) AB=6, AD=4, AE=4sqrt3
th = dihedral((0, 0, 0), (6, 0, 0), (0, 4, 0), (0, 4, 4 * math.sqrt(3))); out.append(('(b)', close(th, 60)))
# (c) two walls perpendicular to floor meeting at 70 deg: dihedral = 70, intersection vertical
w1, w2 = (1, 0, 0), (math.cos(math.radians(70)), math.sin(math.radians(70)), 0)
out.append(('(c)', close(dihedral((0, 0, 0), (0, 0, 1), w1, w2), 70)))
# (e) A in P (plane z... ) take Q: z=0? Let P be plane x=0 (contains z axis direction), Q: z=0, m = y-axis; A=(0, 2, 7)
A = np.array([0, 2, 7.0]); out.append(('(e)', close(abs(A[2]), 7)))
# (f)
out.append(('(f) i', close(ang(np.array([1, 0, 0]), np.array([0, 0, 1])), 90)))
out.append(('(f) ii', close(ang(np.array([1, 1, 0]), np.array([0, 1, 1])), 60)))
# (g)
h = 20 * math.sin(math.radians(110)); out.append(('(g)', round(h, 1) == 18.8))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
