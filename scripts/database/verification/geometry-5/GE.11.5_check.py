# GE.11.5 verification: place points on a circle at the stated arcs, build the vertex by intersecting
# lines (or tangents), and measure the angle directly from coordinates.
import math
from sympy import symbols, solve, Eq
ok = lambda a, b, e=1e-6: abs(a - b) < e
def pt(a, r=3.0): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
def inter(P1, P2, P3, P4):
    x1, y1 = P1; x2, y2 = P2; x3, y3 = P3; x4, y4 = P4
    den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
    return (((x1*y2-y1*x2)*(x3-x4) - (x1-x2)*(x3*y4-y3*x4))/den, ((x1*y2-y1*x2)*(y3-y4) - (y1-y2)*(x3*y4-y3*x4))/den)
def ang(V, P, Q):
    a = (P[0]-V[0], P[1]-V[1]); b = (Q[0]-V[0], Q[1]-V[1])
    return math.degrees(math.atan2(abs(a[0]*b[1] - a[1]*b[0]), a[0]*b[0] + a[1]*b[1]))
def tangent_pt(a, t=1.0):  # a second point on the tangent at angle a
    A = pt(a); return (A[0] - t*math.sin(math.radians(a)), A[1] + t*math.cos(math.radians(a)))
# Section 1 figures
A, B, C, D = pt(120), pt(40), pt(330), pt(200); P = inter(A, C, B, D); print(ok(ang(P, A, B), 105))
A, C, B, D = pt(110), pt(30), pt(250), pt(330); P = inter(A, C, B, D); print(ok(ang(P, A, B), 40), ok(P[0], 6.7193, 1e-3))
A, C, T = pt(130), pt(330), pt(270); P = inter(A, C, T, tangent_pt(270)); print(ok(ang(P, A, T), 40), ok(P[0], 4.3857, 1e-3))
A, B = pt(60), pt(-60); P = inter(A, tangent_pt(60), B, tangent_pt(-60)); print(ok(ang(P, A, B), 60), ok(P[0], 6))
# Example A: arcs AB = 54, CD = 86
A, B, C, D = pt(117), pt(63), pt(323), pt(237); P = inter(A, C, B, D)
print(ok(ang(P, A, B), 70), ok(ang(P, B, C), 110))
# Example B: far 150, near 46 -> place A at 75+90.., use symmetric secants about x-axis
A, B, C, D = pt(105), pt(-105), pt(23), pt(-23)   # far arc AB (through 180) = 150, near arc CD = 46
P = inter(A, C, B, D); print(ok(ang(P, A, B), 52))
# Example C: two tangents with angle 48 -> minor arc 132
A, B = pt(66), pt(-66); P = inter(A, tangent_pt(66), B, tangent_pt(-66)); print(ok(ang(P, A, B), 48))
# Example D: angle 63, arc AB 80 -> arc CD 46
x = symbols('x'); print(solve(Eq(63, (80 + x)/2), x)[0] == 46)
A, B, C, D = pt(140), pt(60), pt(306), pt(260)  # arc AB = 80, arc CD (260..306) = 46
P = inter(A, C, B, D); print(ok(ang(P, A, B), 63))
# Practice
A, B, C, D = pt(150), pt(50), pt(310), pt(270); P = inter(A, C, B, D); print(ok(ang(P, A, B), 70))      # (a) 100 & 40
print(solve(Eq(75, (110 + x)/2), x)[0] == 40)                                                              # (b)
A, B, C, D = pt(115), pt(-115), pt(25), pt(-25); P = inter(A, C, B, D); print(ok(ang(P, A, B), 40))      # (c) far 130 near 50
T = pt(270); A = pt(270 - 200); C = pt(270 + 70)  # far arc T->A going one way = 200? place A so far arc (not containing C) = 200
A = pt(270 + 70 + (360 - 200 - 70)); P = inter(A, C, T, tangent_pt(270)); print(ok(ang(P, A, T), 65))   # (d)
A, B = pt(55), pt(-55); P = inter(A, tangent_pt(55), B, tangent_pt(-55)); print(ok(ang(P, A, B), 70))     # (e) minor 110
A, B = pt(72.5), pt(-72.5); P = inter(A, tangent_pt(72.5), B, tangent_pt(-72.5)); print(ok(ang(P, A, B), 35))  # (f) minor 145
xs = solve(Eq(50, (3*x + x + 20)/2), x)[0]; print(xs == 20, 3*xs == 60, xs + 20 == 40)                    # (g)
A, B = pt(75), pt(-75); P = inter(A, tangent_pt(75), B, tangent_pt(-75)); print(ok(ang(P, A, B), 30), 150/360 == 5/12)  # (h)
