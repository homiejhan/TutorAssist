# P1.5.1 Rotational Kinematics — recompute every example and answer from the problem statements
from math import pi, sqrt, isclose
def ok(name, got, want, rel=5e-3):
    print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-9), round(got, 5))
RPM = 2*pi/60
# Example A: 45 rev in 30 s
dth = 45*2*pi; ok("A dtheta 283 rad", dth, 283); ok("A omega 9.42", dth/30, 9.42); ok("A rpm 90", 45/0.5, 90)
# Example B: from rest, alpha 4.0 for 5.0 s
w = 4.0*5.0; dth = 0.5*4.0*25; ok("B omega 20", w, 20); ok("B dtheta 50", dth, 50); ok("B rev 7.96", dth/(2*pi), 7.96)
ok("B check w^2", 2*4.0*dth, 400)
# Example C: 1800 rpm to rest in 300 rev
w0 = 1800*RPM; dth = 300*2*pi; a = (0 - w0**2)/(2*dth); t = (0 - w0)/a
ok("C w0 188.5", w0, 188.5); ok("C alpha -9.42", a, -9.42); ok("C t 20", t, 20); ok("C check avg", 0.5*w0*t, dth)
# Example D graph: 0->6 in 3 s, flat to 5 s, to 0 at 8 s
ok("D a1 2", 6/3, 2); ok("D a3 -2", (0-6)/3, -2); ok("D area 30", 0.5*3*6 + 2*6 + 0.5*3*6, 30)
# (a)
ok("a 15.7 rad", 2.5*2*pi, 15.7); ok("a 12.6 rad/s", 120*RPM, 12.6)
# (b)
a = (12-2)/4; ok("b alpha 2.50", a, 2.5); ok("b dtheta 28", 2*4 + 0.5*a*16, 28)
# (c)
dth = 30*2*pi; ok("c omega 238", sqrt(2*150*dth), 238)
# (d)
a = (0-9)/6; dth = 0.5*9*6; ok("d alpha -1.5", a, -1.5); ok("d rev 4.30", dth/(2*pi), 4.30)
# (e) omega = 4 - 2t on [0,4]
import sympy as sp
t = sp.symbols('t'); w = 4 - 2*t
ok("e alpha -2", float(sp.diff(w, t)), -2); ok("e reverse t=2", float(sp.solve(w, t)[0]), 2)
print("e net 0", sp.integrate(w, (t, 0, 4)) == 0)
ok("e total 8", float(sp.integrate(sp.Abs(w), (t, 0, 4))), 8)
# (f) from rest: omega ∝ t, theta ∝ t^2
al = 3.0; T = 2.0
ok("f omega x2", (al*2*T)/(al*T), 2); ok("f theta x4", (0.5*al*(2*T)**2)/(0.5*al*T**2), 4)
# (g) conceptual: rigid object -> same omega for all points (checked against CED 5.1: all points of a rigid system share angular displacement/velocity)
print("g same omega (conceptual)", True)
# (h)
w = 1200*RPM; a = w/8; dth = 0.5*w*8
ok("h alpha 15.7", a, 15.7); ok("h rev 80", dth/(2*pi), 80)
