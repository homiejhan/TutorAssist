# GE.11.3 verification: arcs from point positions on a circle (polar angles), chords from coordinates.
import math
from sympy import symbols, solve, Eq
ok = lambda a, b, e=1e-9: abs(a - b) < e
def pt(a, r=1.0): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
def ccw(a, b):  # arc measure going counterclockwise from angle a to angle b
    return (b - a) % 360
# Section 1 figures
print(ok(ccw(30, 150), 120), ok(360 - 120, 240))
print(ok(ccw(0, 100) + ccw(100, 210), 210), ok(ccw(0, 100) + ccw(100, 210) + ccw(210, 360), 360))
print(ok(math.dist(pt(20), pt(95)), math.dist(pt(160), pt(235))))   # equal arcs -> equal chords
# Example A: A at 180, C at 0, B at 116, D at 310
A, C, B, D = 180, 0, 116, 310
print(ok(ccw(B, A), 64), ok(ccw(D, C + 360) , 50), ok(ccw(C, B), 116), ok(ccw(A, D), 130))
print(ok(360 - ccw(B, A), 296), ok(ccw(A, D) + ccw(D, 360) + ccw(0, B), 296))
# Example B
x = symbols('x'); xs = solve(Eq((3*x + 10) + 2*x + (5*x - 20), 360), x)[0]
print(xs == 37, (3*xs + 10, 2*xs, 5*xs - 20) == (121, 74, 165))
# Example C
y = symbols('y'); ys = solve(Eq(4*y - 6, 2*y + 40), y)[0]; print(ys == 23, 4*ys - 6 == 86)
# Example D
print([54/240*360, 90/240*360, 96/240*360] == [81, 135, 144])
# Practice
P, R, Q = 180, 0, 108
print(ok(ccw(Q, P), 72), ok(360 - 72, 288), ok(ccw(R, Q), 108))   # (a)
print(360 - 47 == 313)                                             # (b)
print(141 - 58 == 83)                                              # (c)
xs = solve(Eq((x + 20) + 2*x + (3*x + 40), 360), x)[0]; print(xs == 50, (xs + 20, 2*xs, 3*xs + 40) == (70, 100, 190))  # (d)
z = symbols('z'); zs = solve(Eq(3*z - 2, z + 12), z)[0]; print(zs == 7, 3*zs - 2 == 19)   # (e)
print(360/5 == 72, 2*72 == 144)                                    # (f)
print(ok(math.dist(pt(0, 10), pt(60, 10)), 10), ok(math.dist(pt(0, 10), pt(90, 10)), 10*math.sqrt(2)), round(10*math.sqrt(2), 1) == 14.1)  # (g)
from fractions import Fraction as F; print([F(105, 300)*360, F(75, 300)*360, F(120, 300)*360] == [126, 90, 144])    # (h)
