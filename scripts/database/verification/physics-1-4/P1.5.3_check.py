# P1.5.3 Torque — recompute with vector cross products tau_z = r_x F_y - r_y F_x (ccw positive)
from math import pi, sqrt, isclose, sin, cos, radians
def ok(name, got, want, rel=5e-3):
    print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-9), round(got, 5))
def tau(r, F):  # r=(x,y) from axis, F=(Fx,Fy)
    return r[0]*F[1] - r[1]*F[0]
def vec(mag, deg): return (mag*cos(radians(deg)), mag*sin(radians(deg)))
# Example A
ok("A perp 20", tau((0.25, 0), vec(80, 90)), 20)
ok("A 60deg 17.3", tau((0.25, 0), vec(80, 60)), 17.3); ok("A lever arm 0.217", 0.25*sin(radians(60)), 0.217)
# Example B: hinge at x=0
t = tau((1, 0), (0, 40)) + tau((2, 0), (0, -25)) + tau((3, 0), vec(20, 30)) + tau((0, 0), (5, 7))
ok("B net +20", t, 20); ok("B 20N term 30", tau((3, 0), vec(20, 30)), 30)
# Example C: 50 N down at x=2 of 2 m beam
ok("C left -100", tau((2, 0), (0, -50)), -100); ok("C center -50", tau((1, 0), (0, -50)), -50); ok("C right 0", tau((0, 0), (0, -50)) + 1e-12, 1e-12)
# (a)
ok("a 18", tau((0.30, 0), (0, 60)), 18)
# (b)
ok("b 11.6", tau((0.30, 0), vec(60, 40)), 11.6); ok("b arm 0.193", 0.30*sin(radians(40)), 0.193)
# (c)
ok("c 13.5", 0.90*15, 13.5); ok("c 45 N", 13.5/0.30, 45)
# (d) pivot at x=1
t = tau((-1, 0), (0, -30)) + tau((2, 0), (0, -20)) + tau((3, 0), (0, 15))
ok("d +35", t, 35)
# (e) pole at 60 deg, F = 50 N to the left
r = vec(1.2, 60); t = tau(r, (-50, 0)); ok("e 52.0 ccw", t, 52.0)
# angle between r and F
import math
ang = math.degrees(math.acos((r[0]*-50)/(1.2*50))); ok("e theta 120", ang, 120)
ok("e lever arm 1.04", r[1], 1.04)
# diagram angle at hinge: top at (0.6, 1.0392)
ok("e diagram top", math.degrees(math.atan2(1.0392, 0.6)), 60, 1e-3)
# (f)
r0, F0 = 0.3, 50
ok("f unchanged", (2*r0)*(F0/2)/(r0*F0), 1); ok("f halves", sin(radians(30))/sin(radians(90)), 0.5)
# (g) conceptual: line of action through the axis -> r_perp = 0 (CED 5.3)
ok("g zero", abs(tau((0.8, 0), (-200, 0))) + 1, 1)
# (h) crank 0.17 m, 500 N down
ok("h horizontal 85", abs(tau((0.17, 0), (0, -500))), 85)
ok("h 30 below 73.6", abs(tau(vec(0.17, -30), (0, -500))), 73.6)
ok("h straight down 0", abs(tau(vec(0.17, -90), (0, -500))) + 1, 1)
