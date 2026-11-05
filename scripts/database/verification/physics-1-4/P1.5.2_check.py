# P1.5.2 Connecting Linear and Rotational Motion — recompute from problem statements
from math import pi, sqrt, isclose, sin, cos, radians, hypot
def ok(name, got, want, rel=5e-3):
    print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-9), round(got, 5))
RPM = 2*pi/60
# gold box: 0.5 m at 60 rpm
ok("gold v 3.1", 0.5*60*RPM, 3.14)
# Example A figure: tangent vectors scaled to v, at 60 deg
for r, v, tip in [(2, 1.0, (0.134, 2.232)), (4, 2.0, (0.268, 4.464))]:
    x, y = r*cos(radians(60)), r*sin(radians(60))
    tx, ty = x - v*sin(radians(60)), y + v*cos(radians(60))
    print("A figure tip r=%d" % r, isclose(tx, tip[0], abs_tol=2e-3) and isclose(ty, tip[1], abs_tol=2e-3))
w = 0.5
ok("A vP 1.0", 2*w, 1.0); ok("A vC 2.0", 4*w, 2.0); ok("A aP 0.5", w**2*2, 0.5); ok("A aC 1.0", w**2*4, 1.0); ok("A check v2/r", (4*w)**2/4, 1.0)
# Example B
r, al, t = 0.30, 12, 2.0
aT = r*al; om = al*t; v = r*om; ac = om**2*r; a = hypot(aT, ac); s = r*0.5*al*t**2
ok("B aT 3.6", aT, 3.6); ok("B v 7.2", v, 7.2); ok("B ac 172.8", ac, 172.8); ok("B a 173", a, 173); ok("B s 7.2", s, 7.2)
ok("B check s", 0.5*aT*t**2, 7.2)
# Example C
v = 0.040*150; ok("C v 6.0", v, 6.0); ok("C w2 50", v/0.12, 50)
# (a)
ok("a rim 3.00", 0.060*50, 3.0); ok("a inner 1.25", 0.025*50, 1.25)
# (b)
ok("b 50 rad", 4.0/0.080, 50); ok("b 7.96 rev", 4.0/0.080/(2*pi), 7.96)
# (c)
om = 2*pi/60; ok("c v 1.57", 15*om, 1.57); ok("c ac 0.164", om**2*15, 0.164)
# (d)
aT = 0.5*3.0; om = 3.0*2.0; ac = om**2*0.5; ok("d aT 1.5", aT, 1.5); ok("d ac 18", ac, 18); ok("d a 18.1", hypot(aT, ac), 18.1)
# (e)
v = 0.10*6.0; w2 = v/0.035; ok("e chain 0.600", v, 0.6); ok("e w2 17.1", w2, 17.1); ok("e rim 5.83", 0.34*w2, 5.83)
# (f) ratios
w = 1.3; rA = 0.7; rB = 3*rA
ok("f omega 1", w/w, 1); ok("f v 3", (rB*w)/(rA*w), 3); ok("f ac 3", (w**2*rB)/(w**2*rA), 3)
ok("f ac via v^2/r", ((rB*w)**2/rB)/((rA*w)**2/rA), 3)
# (g) wheel from rest with constant alpha: at t = 0, a_T = r alpha != 0 and a_c = (alpha t)^2 r = 0
r, al = 0.40, 5.0
def accel(t):
    om = al*t
    return r*al, om**2*r
aT0, ac0 = accel(0.0)
print("g a_T(0) nonzero", aT0 > 0, "g a_c(0) zero", ac0 == 0, "g total a(0) = r alpha", isclose(hypot(aT0, ac0), r*al))
# numeric: rim speed from v = r*om at small dt grows -> acceleration nonzero though v(0) = 0
dt = 1e-6
print("g speed rises from 0", isclose((r*al*dt - 0)/dt, aT0), "g a_c > 0 later", accel(0.5)[1] > 0)
# (h)
om = 60000*RPM; ac = om**2*0.080
ok("h ac 3.16e6", ac, 3.16e6); ok("h 3.22e5 g", ac/9.8, 3.22e5)
