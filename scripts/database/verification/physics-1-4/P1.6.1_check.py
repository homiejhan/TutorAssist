# P1.6.1 Rotational Kinetic Energy — recompute from statements
from math import pi, sqrt, isclose
import sympy as sp
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 5))
RPM = 2*pi/60
# key idea: sum of 1/2 m (r w)^2 = 1/2 (sum m r^2) w^2 (symbolic, 3 masses)
m1, m2, m3, r1, r2, r3, w = sp.symbols('m1 m2 m3 r1 r2 r3 w', positive=True)
print("derivation", sp.simplify(sum(sp.Rational(1, 2)*m*(r*w)**2 for m, r in [(m1, r1), (m2, r2), (m3, r3)]) - sp.Rational(1, 2)*(m1*r1**2 + m2*r2**2 + m3*r3**2)*w**2) == 0)
# A
I = 0.5*50*0.4**2; om = 300*RPM; ok("A I 4.0", I, 4.0); ok("A w 31.4", om, 31.4); ok("A K 1.97e3", 0.5*I*om**2, 1970)
# B
Kt = 0.5*0.18*144; I = 0.5*0.18*0.13**2; Kr = 0.5*I*1600
ok("B Kt 13.0", Kt, 13.0); ok("B I 1.52e-3", I, 1.52e-3); ok("B Kr 1.22", Kr, 1.22); ok("B total 14.2", Kt + Kr, 14.2); ok("B 9%", Kr/(Kt + Kr), 0.086, 0.06)
# C
Ie = 1.2/3; K1 = 0.5*Ie*9; vcm = 0.5*3; K2 = 0.5*1.2*vcm**2 + 0.5*(1.2/12)*9
ok("C K end 1.8", K1, 1.8); ok("C split 1.8", K2, 1.8); ok("C double count 3.15", K1 + 0.5*1.2*vcm**2, 3.15)
ok("C diagram v ratio 2", 1.5/0.75, (4/2))
# mistakes: rev/s factor (2pi)^2 ~ 39.5
ok("mistake factor ~40", (2*pi)**2, 40, 0.02)
# (a)-(h)
ok("a 60", 0.5*0.3*400, 60)
I = 0.5*2*0.25**2; ok("b 4.93", 0.5*I*(120*RPM)**2, 4.93)
I = 2*1.5*0.4**2; ok("c I 0.48", I, 0.48); ok("c 6.00", 0.5*I*25, 6.0); ok("c check", 2*0.5*1.5*(0.4*5)**2, 6.0)
ok("d 3.25", 0.5*0.5*9 + 0.5*(0.5*0.16)*25, 3.25)
ok("e 40", sqrt(2*2000/2.5), 40)
ok("f triple ->9", (0.5*1*(3*2)**2)/(0.5*1*2**2), 9); ok("f disk->hoop x2", (1.0)/(0.5), 2)
ok("g ratio 5/3", (2/3)/(2/5), 5/3)
I = 4*(1/3)*0.4*0.36; ok("h I 0.192", I, 0.192); ok("h K 23.7", 0.5*I*(2.5*2*pi)**2, 23.7)
