# P1.6.3 Angular Momentum and Angular Impulse — recompute from statements (L_z = m (x vy - y vx))
from math import isclose, sqrt
import sympy as sp
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 5))
t = sp.symbols('t')
# A
I = 0.5*3*0.2**2; ok("A I 0.060", I, 0.06); ok("A L 1.5", I*25, 1.5)
# B: ball moving +x along y = 1.2 ; about O; position Q at distance 2.0 from O -> x = 1.6
m, v = 0.40, 5.0
x = sqrt(2.0**2 - 1.2**2); ok("B Q at x=1.6 (figure)", x, 1.6)
Lz = lambda x, y, vx, vy: m*(x*vy - y*vx)
ok("B L -2.4 (clockwise)", Lz(x, 1.2, v, 0), -2.4); ok("B L at x=-2.5 same", abs(Lz(-2.5, 1.2, v, 0)), 2.4)
ok("B sin check", 2.0*m*v*(1.2/2.0), 2.4)
# C
L0 = 0.3*4; L = L0 + 0.8*3; ok("C L 3.6", L, 3.6); ok("C w 12", L/0.3, 12); ok("C alpha check", 4 + (0.8/0.3)*3, 12)
# D: triangle 0->6 at 2 s -> 0 at 4 s
tau = sp.Piecewise((3*t, t <= 2), (12 - 3*t, True)); J = sp.integrate(tau, (t, 0, 4))
ok("D J 12", J, 12); ok("D w 30", float(J)/0.4, 30)
# (a)
ok("a 1.20", 0.6*0.25*8, 1.2)
# (b)
ok("b 1.50", 0.15*20*0.5, 1.5)
# (c)
ok("c mvr 9", 2*3*1.5, 9); ok("c Iw 9", (2*1.5**2)*(3/1.5), 9)
# (d)
dL = 0.5*(4 - 10); ok("d dL -3", dL, -3); ok("d tau -1.5", dL/2, -1.5)
# (e)
tau = sp.Piecewise((4, t <= 2), (-2, True)); J = sp.integrate(tau, (t, 0, 4))
ok("e L 4", J, 4); ok("e w 16", float(J)/0.25, 16)
# (f)
ok("f dL x2", (5*2*3)/(5*3), 2); ok("f dw x1/2", (6/(2*0.4))/(6/0.4), 0.5)
# (g) conceptual: L = m v r_perp != 0 (CED 6.3 point-object angular momentum)
m = 0.40; ok("g nonzero L (puck 0.4 kg, 2 m/s, r_perp 0.3 m)", abs(Lz(-1, 0.3, 2, 0)), 0.24)
# (h)
ok("h w 1.60", 2*40*5/250, 1.6)
