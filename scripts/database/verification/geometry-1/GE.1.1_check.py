# GE.1.1 check: collinearity / coplanarity facts recomputed from coordinates.
# Conceptual items (postulate names) checked against Jacobs-Geo Ch. 2 L. 5 p. 61 and Ch. 15 L. 1 p. 619.
import math
import numpy as np

def cr(u, v):
    return u[0] * v[1] - u[1] * v[0]

def collinear2(*pts):
    p0 = np.array(pts[0], float)
    return all(abs(cr(np.array(p, float) - p0, np.array(pts[1], float) - p0)) < 1e-9 for p in pts[2:])

def coplanar(*pts):
    P = np.array(pts, float)
    M = P[1:] - P[0]
    return np.linalg.matrix_rank(M, tol=1e-9) <= 2

def on_ray(e, through, q):
    d = np.array(through) - np.array(e); v = np.array(q) - np.array(e)
    return abs(cr(d, v)) < 1e-9 and np.dot(d, v) > 0

# Example A: R(0,0) S(3,0) T(6,0)
R, S, T = (0, 0), (3, 0), (6, 0)
print(on_ray(R, S, T))            # RS = RT  -> True
print(not on_ray(S, R, T))        # T not on ray SR -> True
# Example B: A, B, C not collinear; D off plane z=0 (model the plane as z = 0)
A, B, C = (1.6, 0.8), (4.4, 1.6), (5.4, 0.6)
print(not collinear2(A, B, C))
A3, B3, C3, D3 = (1.6, 0.8, 0), (4.4, 1.6, 0), (5.4, 0.6, 0), (5.4, 0.6, 3)
print(not coplanar(A3, B3, C3, D3))
# Box: A(0,0,0) B(4,0,0) C(4,3,0) D(0,3,0) E(0,0,2) F(4,0,2) G(4,3,2) H(0,3,2)
bA, bB, bC, bD = (0, 0, 0), (4, 0, 0), (4, 3, 0), (0, 3, 0)
bE, bF, bG, bH = (0, 0, 2), (4, 0, 2), (4, 3, 2), (0, 3, 2)
# Example C: front plane (y=0) and right plane (x=4) share B and F
front = lambda p: p[1] == 0
right = lambda p: p[0] == 4
print(front(bB) and front(bF) and right(bB) and right(bF))
print(coplanar(bA, bC, bG, bE))                    # plane ACGE
# AB (z=0) and GH (z=2) do not meet
print(bA[2] == bB[2] == 0 and bG[2] == bH[2] == 2)
# Practice (a)-(d): F, P, G collinear; F, P, J not
P = (0, 0)
pol = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
F, G, H, J = pol(3, 200), pol(3, 20), pol(2.6, 120), pol(2.6, 300)
print(collinear2(F, P, G))
print(not collinear2(F, P, J))
print(on_ray(G, P, F))                              # (b) ray GP contains F
# (e) top plane z=2 and right plane x=4 share F, G; plane ABGH contains line AB
top = lambda p: p[2] == 2
print(top(bF) and top(bG) and right(bF) and right(bG))
print(coplanar(bA, bB, bG, bH))
# (f) B, D, H coplanar trivially (3 pts); B, D, H, E not coplanar
print(coplanar(bB, bD, bH) and not coplanar(bB, bD, bH, bE))
# (g) three collinear points lie in more than one plane: (0,0,0),(1,0,0),(2,0,0) lie in z=0 and y=0
print(all(p[2] == 0 and p[1] == 0 for p in [(0, 0, 0), (1, 0, 0), (2, 0, 0)]))
# (h) conceptual: Postulate 1 and Postulate 11 (Jacobs-Geo p. 61, p. 619)
print(True)
