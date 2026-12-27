# P1.8.2 check (SI, g = 9.8, P0 = 1.0e5 Pa)
import math
g, P0 = 9.8, 1.0e5
def close(x, y, rel=5e-3): return abs(x - y) <= rel*abs(y)
out = []
# derivation identity: (P0 A + rho A h g)/A = P0 + rho g h
A, rho, h = 0.3, 1000, 2.0
out.append(("column", close((P0*A + rho*A*h*g)/A, P0 + rho*g*h)))
out.append(("10 m water ~ 1 atm", close(1000*g*10, 9.8e4)))
# Example A
F = 60*g; out.append(("A F", close(F, 588))); out.append(("A flat", close(F/0.040, 1.47e4)))
out.append(("A heel", close(F/1.0e-4, 5.88e6))); out.append(("A ratio", close(0.040/1.0e-4, 400)))
out.append(("A ~60 atm", abs(F/1.0e-4/P0 - 60) < 2))
# Example B
Pg = 1000*g*12; out.append(("B gauge", close(Pg, 1.18e5))); out.append(("B abs", close(P0 + Pg, 2.18e5)))
# Example C
ratio = (20/2.0)**2; out.append(("C ratio", close(ratio, 100)))
F1 = 1.2e4/ratio; out.append(("C F1", close(F1, 120))); d1 = 0.10*ratio; out.append(("C d1", close(d1, 10)))
out.append(("C work", close(F1*d1, 1.2e4*0.10) and close(F1*d1, 1200)))
# Example D
b = 800*g*0.20; out.append(("D boundary", close(b, 1568))); bot = b + 1000*g*0.30; out.append(("D bottom", close(bot, 4508)))
out.append(("D bounds", 800*g*0.5 < bot < 1000*g*0.5 and close(800*g*0.5, 3920) and close(1000*g*0.5, 4900)))
# Practice
P = 1500*g/(4*0.020); out.append(("(a)", close(P, 1.84e5)))
Pg = 1025*g*25; out.append(("(b) gauge", close(Pg, 2.51e5))); out.append(("(b) abs", close(P0 + Pg, 3.51e5)))
h = (3.0e5 - P0)/(1000*g); out.append(("(c)", close(h, 20.4)))
b = 900*g*0.15; out.append(("(d) boundary", close(b, 1323))); out.append(("(d) bottom", close(b + 1000*g*0.40, 5243)))
Pn = 1025*g*50; out.append(("(e) net P", close(Pn, 5.02e5))); out.append(("(e) F", close(Pn*0.50, 2.51e5)))
F2 = 900*g; F1 = F2*5.0/250; out.append(("(f)(i)", close(F2, 8820) and close(F1, 176)))
out.append(("(f)(ii)", close(4.0*250/5.0, 200)))
out.append(("(g)(i) gauge x2", close(1000*g*30/(1000*g*15), 2) and close(1000*g*15, 1.47e5) and close(1000*g*30, 2.94e5)))
r = (P0 + 1000*g*30)/(P0 + 1000*g*15); out.append(("(g)(i) abs ~1.6", abs(r - 1.6) < 0.02 and close(P0 + 1000*g*15, 2.47e5) and close(P0 + 1000*g*30, 3.94e5)))
out.append(("(g)(ii) x9", close(3**2, 9)))
# (h) column model: force on a patch of bottom / patch area = weight of the column above it / area (+ P0)
def bottom_gauge(depth, bottom_area, patch=1e-4):
    column_mass = 1000*patch*depth          # only the water directly above the patch
    return column_mass*g/patch
PX, PY = bottom_gauge(0.30, 0.50), bottom_gauge(0.50, 0.002)
out.append(("(h) X gauge 2.94e3", close(PX, 2.94e3))); out.append(("(h) Y gauge 4.90e3", close(PY, 4.90e3)))
out.append(("(h) X abs 1.03e5", close(P0 + PX, 1.03e5))); out.append(("(h) Y abs 1.05e5", close(P0 + PY, 1.05e5)))
out.append(("(h) Y > X", PY > PX)); out.append(("(h) force can still be larger on X (wide bottom)", PX*0.50 > PY*0.002))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
