"""GE.14.2 verification: perpendiculars and slants. Independent route: explicit 3-D coordinates
(numpy) — distances computed as point-to-point lengths, perpendicularity via dot products."""
import math
import numpy as np

def d(p, q): return float(np.linalg.norm(np.array(p, float) - np.array(q, float)))
def close(a, b, tol=1e-9): return abs(a - b) < tol

out = []
# key fig 1: AO perpendicular to OB and OC => perpendicular to OD (dot products in 3-D)
O, A = np.array([3.5, 2.5, 0]), np.array([3.5, 2.5, 4.2])
B, C, D = np.array([6.3, 2.5, 0]), np.array([1.0, 4.5, 0]), np.array([5.6, 4.8, 0])
out.append(('fig1', all(abs(np.dot(A - O, X - O)) < 1e-12 for X in (B, C, D))))
# key fig 2: BC = BD -> AC = AD; BE longer -> AE longer
A, B = (3.5, 3, 4), (3.5, 3, 0); C, Dp, E = (1, 3, 0), (5.5, 1.5, 0), (5.6, 5.8, 0)
out.append(('fig2', close(d(B, C), d(B, Dp)) and close(d(A, C), d(A, Dp)) and d(B, E) > d(B, C) and d(A, E) > d(A, C)))
# Example B: A=(0,0,12), plane z=0
A = (0, 0, 12); Cc = (5, 0, 0)
out.append(('Ex B (i)', close(d(A, Cc), 13)))
bd = math.sqrt(15**2 - 12**2); out.append(('Ex B (ii)', close(d(A, (bd, 0, 0)), 15) and close(bd, 9)))
out.append(('Ex B (iii)', 9 > 5 and d(A, (9, 0, 0)) > d(A, Cc)))
# Example C: box 4x3x12
Ab, Bb, Cb, Db, G = (0, 0, 0), (4, 0, 0), (4, 3, 0), (0, 3, 0), (4, 3, 12)
gc = np.array(G) - np.array(Cb)
out.append(('Ex C perp', np.dot(gc, np.array(Bb) - np.array(Cb)) == 0 and np.dot(gc, np.array(Db) - np.array(Cb)) == 0))
out.append(('Ex C', close(d(G, Cb), 12) and close(d(Cb, Ab), 5) and close(d(G, Ab), 13)))
# Example D: A 6 above, slants 3sqrt5 -> projections 3; figure: feet at radius 3 around B
A, Bf = (4, 3.5, 6), (4, 3.5, 0)
feet = [(4 + 3*math.cos(math.radians(t)), 3.5 + 3*math.sin(math.radians(t)), 0) for t in (210, 320, 80)]
out.append(('Ex D', all(close(d(A, f), 3*math.sqrt(5)) for f in feet) and all(close(d(Bf, f), 3) for f in feet)))
# (b)
A = (0, 0, 9); out.append(('(b)', close(d(A, (12, 0, 0)), 15) and close(math.sqrt(41**2 - 81), 40)))
# (c)
A = (0, 0, 8); p1, p2 = math.sqrt(17**2 - 64), math.sqrt(10**2 - 64)
out.append(('(c)', close(p1, 15) and close(p2, 6) and close(d(A, (p1, 0, 0)), 17) and close(d(A, (0, p2, 0)), 10)))
# (d) box 6x8x24
E, Cc = (0, 0, 24), (6, 8, 0)
out.append(('(d)', close(d(E, (0, 0, 0)), 24) and close(d((0, 0, 0), Cc), 10) and close(d(E, Cc), 26)))
# (e)
out.append(('(e)', close(math.sqrt(13**2 - 25), 12)))
# (f) conceptual: Kiselev §32, §34, §19 (a slant (1,0,1) is perpendicular to the line along y in plane z=0 but not to the plane)
s = np.array([1, 0, 1]); out.append(('(f) iii counterexample', np.dot(s, [0, 1, 0]) == 0 and np.dot(s, [1, 0, 0]) != 0))
# (g)
out.append(('(g)', close(d((0, 0, 6), (2.5, 0, 0)), 6.5)))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
