# GE.11.4 verification: measure inscribed / central / tangent-chord angles from coordinates of points
# placed on a circle at the given arc positions (independent of Theorem 63).
import math
from sympy import symbols, solve, Eq
ok = lambda a, b, e=1e-9: abs(a - b) < e
def pt(a, r=3.0): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
def ang(V, P, Q):
    a = (P[0]-V[0], P[1]-V[1]); b = (Q[0]-V[0], Q[1]-V[1])
    return math.degrees(math.atan2(abs(a[0]*b[1] - a[1]*b[0]), a[0]*b[0] + a[1]*b[1]))
O = (0, 0)
# Section 1 figures
print(ok(ang(pt(250), pt(20), pt(120)), 50), ok(ang(O, pt(20), pt(120)), 100))
print(all(ok(ang(pt(t), pt(20), pt(120)), 50) for t in (200, 250, 300)))
print(ok(ang(pt(130), pt(180), pt(0)), 90))
A, C, T = pt(270), pt(38), (4, -3); print(ok(ang(A, C, T), 64))
# Example A: A at 300, C at 24 (arc 84), B at 150, D at 210
print(ok(ang(pt(150), pt(300), pt(24)), 42), ok(ang(O, pt(300), pt(24)), 84), ok(ang(pt(210), pt(300), pt(24)), 42))
# Example B: diameter AB, angle CAB = 35 -> C placed so that arc BC = 70 (C at 70 deg with A at 180, B at 0)
A, B, Cc = pt(180), pt(0), pt(70)
print(ok(ang(A, Cc, B), 35), ok(ang(Cc, A, B), 90), ok(ang(B, A, Cc), 55), ok(ang(O, B, Cc), 70), ok(ang(O, A, Cc), 110))
# Example C
x = symbols('x'); xs = solve(Eq(3*x + 4, 5*x - 18), x)[0]; print(xs == 11, 3*xs + 4 == 37, 2*(3*xs + 4) == 74)
# Example D: tangent at A (270), C at 38, B at 160
A, C, B = pt(270), pt(38), pt(160); print(ok(ang(A, C, (4, -3)), 64), ok(ang(B, A, C), 64))
# Practice
print(ok(ang(pt(200), pt(0), pt(110)), 55))                               # (a) arc 110
print(ok(2*ang(pt(250), pt(0), pt(76)), 76))                              # (b) arc 76 <-> angle 38
print(ok(ang(pt(250), pt(0), pt(130)), 65), ok(ang(pt(65), pt(0), pt(130)), 115))   # (c)
print(ok(math.hypot(6, 8), 10))                                           # (d)
y = symbols('y'); ys = solve(Eq(2*y + 10, 4*y - 20), y)[0]; print(ys == 15, 2*ys + 10 == 40)  # (e)
P, Q = pt(270), pt(270 + 144); print(ok(ang(P, Q, (4, -3)), 72), 360 - 144 == 216)  # (f)
A, B, C = pt(0), pt(100), pt(250)  # arcs AB = 100, BC = 150, CA = 110
print(ok(ang(C, A, B), 50), ok(ang(A, B, C), 75), ok(ang(B, A, C), 55))  # (g)
print(ok(ang(pt(250), pt(0), pt(140)), 70))                               # (h)
