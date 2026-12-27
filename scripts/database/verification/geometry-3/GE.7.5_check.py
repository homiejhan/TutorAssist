import math, sympy as sp
from fractions import Fraction as F
def regular(n, r=1.0):
    return [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n)) for k in range(n)]
def same_set(A, B, tol=1e-9):
    return all(any(math.dist(p, q) < tol for q in B) for p in A) and len(A) == len(B)
def rot(P, deg):
    t = math.radians(deg); return (P[0]*math.cos(t) - P[1]*math.sin(t), P[0]*math.sin(t) + P[1]*math.cos(t))
def refl_line(P, deg):
    t = math.radians(2*deg); return (P[0]*math.cos(t) + P[1]*math.sin(t), P[0]*math.sin(t) - P[1]*math.cos(t))
def rot_syms(pts):
    return [a for a in range(1, 360) if same_set([rot(p, a) for p in pts], pts, 1e-6)]
def line_syms(pts):
    return [a / 2 for a in range(0, 360) if same_set([refl_line(p, a / 2) for p in pts], pts, 1e-6)]
# regular polygons: n lines, n-fold, point symmetry iff even
ok = True
for n in (5, 6, 8, 9):
    P = regular(n)
    rs = rot_syms(P); ls = line_syms(P)
    ok &= rs == [k * 360 // n for k in range(1, n)] if 360 % n == 0 else False
    ok &= len(ls) == n and ((180 in rs) == (n % 2 == 0))
print(ok)
# Example A pentagon: rotations 72,144,216,288; no 180
print(rot_syms(regular(5)) == [72, 144, 216, 288])
# Example B rectangle 4 x 2.4 centred: 2 lines (0, 90 deg), 2-fold
R = [(2, 1.2), (-2, 1.2), (-2, -1.2), (2, -1.2)]
print(rot_syms(R) == [180] and line_syms(R) == [0.0, 90.0])
# table rows: parallelogram, rhombus, square, iso trapezoid, kite (centred appropriately)
para = [(2.5, 0.7), (-1.5, 0.7), (-2.5, -0.7), (1.5, -0.7)]
rh = [(3, 0), (0, 1.5), (-3, 0), (0, -1.5)]
sq = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
it = [(-3, 0), (3, 0), (1.5, 2), (-1.5, 2)]
kite = [(0, -3), (1.5, 0), (0, 1.2), (-1.5, 0)]
print(rot_syms(para) == [180] and line_syms(para) == [] and rot_syms(rh) == [180] and len(line_syms(rh)) == 2
      and rot_syms(sq) == [90, 180, 270] and len(line_syms(sq)) == 4 and rot_syms(it) == [] and line_syms(it) == [90.0]
      and rot_syms(kite) == [] and line_syms(kite) == [90.0])
# Example C
W = [(3, 1), (-1, 2), (-3, -1), (1, -2)]
print(rot_syms(W) == [180] and line_syms(W) == [] and (3 - (-1))**2 + (1 - 2)**2 == 17 and 2**2 + 3**2 == 13 and F(-1, 4) * F(3, 2) != -1)
# Example D
x = sp.symbols('x'); f = x**3 - 4*x
print(sp.simplify(f.subs(x, -x) + f) == 0 and sp.simplify(f.subs(x, -x) - f) != 0 and f.subs(x, 1) == -3 and f.subs(x, -1) == 3)
# (a) (b)
print(len(line_syms(regular(8))) == 8 and rot_syms(regular(8))[0] == 45 and 180 in rot_syms(regular(8))
      and len(line_syms(regular(9))) == 9 and rot_syms(regular(9))[0] == 40 and 180 not in rot_syms(regular(9)))
# (c)
print([k * 60 for k in range(1, 6)] == [60, 120, 180, 240, 300])
# (d) covered by table check above; (e) letters: checked by inspection of block capitals H, N, T, X (conceptual)
H = [(-1, -1), (-1, 1), (1, -1), (1, 1), (-1, 0), (1, 0)]  # H as endpoints of strokes
N = [(-1, -1), (-1, 1), (1, 1), (1, -1)]  # N strokes: left up, diagonal (-1,1)-(1,-1), right up
print(180 in rot_syms(H) and len(line_syms(H)) >= 2)
# (f)
Q = [(4, 0), (0, 2), (-4, 0), (0, -2)]
print(rot_syms(Q) == [180] and line_syms(Q) == [0.0, 90.0])
# (g)
print(360 % 50 != 0 and (8 * 50) % 360 == 40 and 360 % 40 == 0)
# (h) y = 1/x: xy = 1 invariant under (-x,-y), (y,x), (-y,-x); not under (-x,y)
X, Y = sp.symbols('X Y'); g = X*Y - 1
print(sp.expand(g.subs({X: -X, Y: -Y}, simultaneous=True) - g) == 0 and sp.expand(g.subs({X: Y, Y: X}, simultaneous=True) - g) == 0
      and sp.expand(g.subs({X: -Y, Y: -X}, simultaneous=True) - g) == 0 and sp.expand(g.subs({X: -X}) - g) != 0)
