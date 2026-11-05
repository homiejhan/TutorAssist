# GE.11.2 verification: tangent points computed in coordinates; tangency checked by perpendicularity
# and by the line meeting the circle once (discriminant 0).
import math
from sympy import symbols, solve, Eq
ok = lambda a, b, e=1e-6: abs(a - b) < e
def tangent_point(r, d):
    """circle radius r at origin, external point P=(d,0): upper tangent point."""
    ax = r*r/d; return (ax, math.sqrt(r*r - ax*ax))
def perp(O, A, P):
    return abs((A[0]-O[0])*(P[0]-A[0]) + (A[1]-O[1])*(P[1]-A[1])) < 1e-6
def meets_once(r, A, P):
    """line A->P meets circle x^2+y^2=r^2 in exactly one point (discriminant 0)."""
    dx, dy = P[0]-A[0], P[1]-A[1]
    a = dx*dx + dy*dy; b = 2*(A[0]*dx + A[1]*dy); c = A[0]**2 + A[1]**2 - r*r
    return abs(b*b - 4*a*c) < 1e-6 * a
# figures
A = (1.2857, 2.7105); print(ok(math.hypot(*A), 3, 1e-3), abs((A[0])*(7-A[0]) + A[1]*(0-A[1])) < 1e-3)
A, B, C, Q = (0.6429, 2.9303), (7.3214, 1.4652), (0.3214, 1.4652), (7, 0)
print(ok(math.hypot(*A), 3, 1e-3), ok(math.dist(B, Q), 1.5, 1e-3), ok(math.dist(A, B), math.sqrt(49 - 2.25), 1e-3))
# Example A
A = tangent_point(5, 13); P = (13, 0)
print(perp((0, 0), A, P), meets_once(5, A, P), ok(math.dist(A, P), 12))
# Example B: OA=8, AP=15, OP=17 -> angle OAP right
print(8**2 + 15**2 == 17**2, 8**2 + 15**2 != 18**2)
# Example C
x = symbols('x'); xs = solve(Eq(3*x - 4, x + 10), x)[0]; print(xs == 7, 3*xs - 4 == 17)
# angle AOB for angle APB = 54: build P on x-axis so that angle APB = 54 with r=1
r = 1; d = r / math.sin(math.radians(27)); A = tangent_point(r, d)
print(ok(math.degrees(2*math.atan2(A[1], A[0])), 126))
# Example D: R=9, r=4, d=13 -> external tangent
O, Q = (0, 0), (13, 0); A, B = (3.4615, 8.3077), (14.5385, 3.6923)
print(ok(math.hypot(*A), 9, 1e-3), ok(math.dist(B, Q), 4, 1e-3), ok(math.dist(A, B), 12, 1e-3), perp(O, A, B) or abs(A[0]*(B[0]-A[0]) + A[1]*(B[1]-A[1])) < 1e-2)
# Practice
print(ok(math.hypot(7, 24), 25))                                  # (a)
A = tangent_point(6, 10); print(ok(math.dist(A, (10, 0)), 8))      # (b)
print(9**2 + 12**2 != 16**2)                                      # (c)
xs = solve(Eq(2*x + 5, 4*x - 3), x)[0]; print(xs == 4, 2*xs + 5 == 13)   # (d)
print((4+6, 6+5, 5+4) == (10, 11, 9), 2*(4+6+5) == 30)            # (e)
# (e) independent: a triangle with sides 10, 11, 9 has incircle tangent lengths s - opposite side
s = 15; print((s - 11, s - 9, s - 10) == (4, 6, 5))  # AD = s - BC, BE = s - CA, CF = s - AB
d = 1 / math.sin(math.radians(25)); A = tangent_point(1, d); print(ok(math.degrees(2*math.atan2(A[1], A[0])), 130))  # (f)
print(ok(math.sqrt(17**2 - 8**2), 15))                            # (g)
h = 200/5280; A = tangent_point(3960, 3960 + h); print(round(math.dist(A, (3960 + h, 0)), 1) == 17.3)  # (h)
