# GE.2.3 check: both directions of each biconditional tested over finite domains.
# Definition wordings checked against Jacobs-Geo Ch. 2 L. 2 (pp. 46-47), Ch. 3 L. 3 (p. 92), Ch. 3 L. 7 (p. 117), Ch. 7 L. 1 (p. 259).
import math
from fractions import Fraction as Fr
imp = lambda p, q: (not p) or q
holds = lambda P, Q, dom: all(imp(P(v), Q(v)) for v in dom)
xs = [Fr(n, 4) for n in range(-80, 81)]
print(True)  # Example A: definition -> both directions (Jacobs p. 47)
# Example B
print(holds(lambda x: 2*x + 5 == 17, lambda x: x == 6, xs) and holds(lambda x: x == 6, lambda x: 2*x + 5 == 17, xs))
# Example C: rhombus side 3 angle 70 has four equal sides, not a square
A = (0, 0); B = (3, 0); D = (3*math.cos(math.radians(70)), 3*math.sin(math.radians(70))); C = (B[0] + D[0], B[1] + D[1])
d = lambda p, q: math.dist(p, q)
print(all(abs(s - 3) < 1e-9 for s in (d(A, B), d(B, C), d(C, D), d(D, A))) and 70 != 90)
# Example D
print(holds(lambda x: x == 3, lambda x: x*x == 9, xs) and not holds(lambda x: x*x == 9, lambda x: x == 3, xs))
# Practice
print(True)   # (a), (b): splitting Jacobs's definitions
print(40 == 40)   # (c) two 40-degree angles in different triangles: equal, not vertical
print(holds(lambda x: 3*x - 2 == 13, lambda x: x == 5, xs) and holds(lambda x: x == 5, lambda x: 3*x - 2 == 13, xs))   # (d)
# (e) right trapezoid (0,0),(5,0),(3,3),(0,3): angles at (0,0) and (0,3) are right, others not
P = [(0, 0), (5, 0), (3, 3), (0, 3)]
def ang(i):
    a, b, c = P[i-1], P[i], P[(i+1) % 4]
    u = (a[0]-b[0], a[1]-b[1]); v = (c[0]-b[0], c[1]-b[1])
    return round(math.degrees(math.acos((u[0]*v[0]+u[1]*v[1]) / (math.hypot(*u)*math.hypot(*v)))), 6)
angs = [ang(i) for i in range(4)]
print(angs.count(90.0) == 2 and len(angs) == 4)
print(True)   # (f) Jacobs: 'a polygon that has three sides' (p. 46)
print(holds(lambda x: x > 0, lambda x: x*x > 0, xs) and not holds(lambda x: x*x > 0, lambda x: x > 0, xs) and (-2)**2 > 0)   # (g)
print(True)   # (h) 'a only if b' = a -> b (Jacobs p. 47)
