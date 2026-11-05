# GE.11.6 verification: (1) figures — the four points really lie on one circle;
# (2) answers — build a circle, cut it with lines through P, and measure the pieces by line-circle intersection.
import math, sys
from sympy import symbols, solve, Eq
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); from circ import circ3, along, tangent_pts
ok = lambda a, b, e=1e-6: abs(a - b) < e
def cut(P, deg, O, r):
    """distances from P to the circle along direction deg (sorted, signed: inside P gives one negative)."""
    dx, dy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    fx, fy = P[0] - O[0], P[1] - O[1]
    b = 2*(fx*dx + fy*dy); c = fx*fx + fy*fy - r*r
    disc = math.sqrt(b*b - 4*c); return sorted([(-b - disc)/2, (-b + disc)/2])
def on_circle(pts):
    O, r = circ3(*pts[:3]); return all(ok(math.dist(O, q), r, 1e-3) for q in pts)
# figures
print(on_circle([(-5, 0), (3, 0), (-1.4339, -2.0479), (3.4415, 4.9149)]))
print(on_circle([(3, 0), (10, 0), (3.3922, 2.1197), (6.3604, 3.9744)]))
O, r = (6.5, 4), math.dist((6.5, 4), (4, 0)); print(ok(math.dist((0, 0), (2.0737, 5.6303)), 6, 1e-3), ok(math.dist(O, (2.0737, 5.6303)), r, 1e-3))
print(on_circle([(-6, 0), (4, 0), (-1.0261, -2.8191), (2.7362, 7.5175)]))
print(on_circle([(4, 0), (12, 0), (2.2981, 1.9284), (12.2567, 10.2846)]))
O, r = (12.5, 6), math.dist((12.5, 6), (5, 0)); print(ok(math.dist((0, 0), (3.5044, 9.3659)), 10, 1e-3), ok(math.dist(O, (3.5044, 9.3659)), r, 1e-3))
# Example A: circle through A(-6,0) B(4,0) C (3 from P at 250 deg); measure PD along 70 deg
P = (0, 0); A, B, C = (-6, 0), (4, 0), along(P, 250, 3); O, r = circ3(A, B, C)
t = cut(P, 70, O, r); print(ok(t[1], 8), ok(-t[0], 3))
# Example B: x(x+4) = 60
x = symbols('x', positive=True); print(solve(Eq(x*(x + 4), 60), x) == [6])
A, B, C = (-5, 0), (12, 0), along(P, 245, 6); O, r = circ3(A, B, C); t = cut(P, 65, O, r); print(ok(t[1], 10))
# Example C: secants PA=4, PB=12, PC=3 -> PD along 40 deg
A, B, C = (4, 0), (12, 0), along(P, 40, 3); O, r = circ3(A, B, C); t = cut(P, 40, O, r); print(ok(t[0], 3), ok(t[1], 16), ok(t[1] - t[0], 13))
# Example D: PA=5, PB=20 -> PT
O = (12.5, 6); r = math.dist(O, (5, 0)); T = tangent_pts(P, O, r)[0]; print(ok(math.dist(P, T), 10))
# Practice (each: build a circle from three points and measure the fourth)
A, B, C = (-3, 0), (10, 0), along(P, 230, 5); O, r = circ3(A, B, C); print(ok(cut(P, 50, O, r)[1], 6))       # (a)
Cc, Dd, Bb = (-4, 0), (6, 0), along(P, 215, 8); O, r = circ3(Cc, Dd, Bb); print(ok(cut(P, 35, O, r)[1], 3))  # (b) PA along 35 deg
print(solve(Eq(x*2*x, 32), x) == [4])                                                                       # (c)
A, B, C = (5, 0), (14, 0), along(P, 30, 7); O, r = circ3(A, B, C); t = cut(P, 30, O, r); print(ok(t[1], 10), ok(t[1] - t[0], 3))  # (d)
A, C, D = (6, 0), along(P, 30, 8), along(P, 30, 18); O, r = circ3(A, C, D); t = cut(P, 0, O, r); print(ok(t[1] - t[0], 18))  # (e)
O, r = circ3((8, 0), (18, 0), (13, 7)); T = tangent_pts(P, O, r)[0]; print(ok(math.dist(P, T), 12))         # (f) PB = 18 gives PT = 12
xs = solve(Eq(x*(x + 9), 36), x); print(xs == [3])                                                           # (g)
# (h) circle through (-20,0),(20,0),(0,8)
O, r = circ3((-20, 0), (20, 0), (0, 8)); print(ok(r, 29))
