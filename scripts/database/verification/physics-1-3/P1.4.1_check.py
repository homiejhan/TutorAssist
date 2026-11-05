# P1.4.1 Linear Momentum - recompute from problem statements.
import math
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)

# Ex A
pc, pb = 1500*20, 0.0080*450
print("Ex A", pc == 3.0e4, sf3(pb, 3.6), pb/pc < 1/8000)
# Ex B
p = 2.0*3.0 + 3.0*(-1.5); vcm = p/5.0
x0 = (2.0*0 + 3.0*6.0)/5.0; x1 = (2.0*(0 + 3.0) + 3.0*(6.0 - 1.5))/5.0
t_meet = (6.0 - 0)/(3.0 + 1.5)  # carts close at 4.5 m/s; they must not have met by t = 1 s
print("Ex B", abs(p - 1.5) < 1e-12, abs(vcm - 0.30) < 1e-12, abs(x0 - 3.6) < 1e-12, abs(x1 - 3.9) < 1e-12, abs((x1 - x0) - vcm) < 1e-12,
      0 + 3.0 == 3.0 and abs(6.0 - 1.5 - 4.5) < 1e-12, t_meet > 1.0)
# Ex C
px, py = 0.50*4.0, 0.25*6.0
P = math.hypot(px, py); th = math.degrees(math.atan2(py, px))
print("Ex C", P == 2.5, sf3(th, 36.9), sf3(P/0.75, 3.33), sf3(math.hypot(px/0.75, py/0.75), 3.33), sf3(px/0.75, 2.67))

# Practice
print("(a)", sf3(0.057*50, 2.85))
print("(b)", abs(455/65 - 7.0) < 1e-12)
print("(c)", abs(0.40*(-8.0) + 3.2) < 1e-12)
pd = 1.2*2.5 + 0.80*(-4.0)
print("(d)", abs(pd + 0.20) < 1e-12, abs(pd/2.0 + 0.10) < 1e-12)
px, py = 3.0*2.0, 2.0*(-4.0)
print("(e)", math.hypot(px, py) == 10, sf3(math.degrees(math.atan2(-py, px)), 53.1), math.hypot(px, py)/5.0 == 2.0)
m, v = 1100.0, 24.0
print("(f)", abs((3*m*v/2)/(m*v) - 1.5) < 1e-12, abs((0.5*3*m*(v/2)**2)/(0.5*m*v**2) - 0.75) < 1e-12)
print("(g)", abs(2.0*3.0/2.0 - 3.0) < 1e-12)
print("(h)", 1.5*2.0 + 1.5*(-2.0) == 0, abs(2*0.5*1.5*2.0**2 - 6.0) < 1e-12)
