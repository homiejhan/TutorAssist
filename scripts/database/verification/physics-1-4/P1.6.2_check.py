# P1.6.2 Torque and Work — recompute from statements
from math import pi, sqrt, isclose
import sympy as sp
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 5))
th = sp.symbols('theta')
# A
ok("A dtheta 157", 25*2*pi, 157); ok("A W 1.88e3", 12*25*2*pi, 1880)
# B
W = 6.0*4*2*pi; ok("B W 151", W, 151); ok("B omega 19.4", sqrt(2*W/0.8), 19.4); ok("B kin check", sqrt(2*(6/0.8)*8*pi), 19.4)
# C
K0 = 0.5*2*900; ok("C K0 900", K0, 900); ok("C dtheta 60", K0/15, 60); ok("C rev 9.55", K0/15/(2*pi), 9.55)
ok("C kin check", (0 - 900)/(2*(-15/2.0)), 60)
# D: tau = 2 theta on [0,4], 8 on [4,6]
tau = sp.Piecewise((2*th, th <= 4), (8, True)); W = sp.integrate(tau, (th, 0, 6))
ok("D W 32", W, 32); ok("D omega 16", sqrt(2*float(W)/0.25), 16); ok("D first part 16", sp.integrate(2*th, (th, 0, 4)), 16)
# (a)
ok("a 84.8", 4.5*3*2*pi, 84.8)
# (b)
ok("b 11.8", 0.25*30*pi/2, 11.8)
# (c)
ok("c 10.0", sqrt(2*3*10/0.6), 10)
# (d)
K0 = 0.5*1.5*2500; ok("d 750 rad", K0/2.5, 750); ok("d 119 rev", K0/2.5/(2*pi), 119)
# (e) tau = 6 on [0,3], -3 theta + 15 on [3,5]
tau = sp.Piecewise((6, th <= 3), (-3*th + 15, True)); W = sp.integrate(tau, (th, 0, 5))
ok("e W 24", W, 24); ok("e omega 20", sqrt(2*float(W)/0.12), 20)
ok("e graph zero at 5", -3*5 + 15 + 1, 1)
# (f)
ok("f K x2", (3*2*1.0)/(3*1.0), 2); ok("f omega x1.41", sqrt(2), 1.41)
# (g)
t0, d0 = 2.0, 3.0; ok("g equal work", (2*t0)*(d0/2)/(t0*d0), 1)
# (h)
W = 0.30*40*5*2*pi; ok("h W 377", W, 377); ok("h h 7.69", W/(5*9.8), 7.69)
