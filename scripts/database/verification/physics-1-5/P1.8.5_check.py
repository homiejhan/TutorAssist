# P1.8.5 check (SI, g = 9.8)
import math
g, rw, ra, P0 = 9.8, 1000.0, 1.2, 1.0e5
def close(x, y, rel=5e-3): return abs(x - y) <= rel*abs(y)
def bern_P2(P1, v1, y1, v2, y2, rho=rw): return P1 + rho*g*y1 + 0.5*rho*v1**2 - rho*g*y2 - 0.5*rho*v2**2
out = []
# derivation: work-energy per volume reproduces Bernoulli for arbitrary numbers
P1, v1, y1, v2, y2 = 2e5, 1.3, 0.4, 2.9, 1.7
P2 = bern_P2(P1, v1, y1, v2, y2)
dV = 1e-3
out.append(("derivation", close((P1 - P2)*dV, 0.5*rw*dV*(v2**2 - v1**2) + rw*dV*g*(y2 - y1))))
out.append(("no-flow limit", close(bern_P2(P0, 0, 3.0, 0, 0), P0 + rw*g*3.0)))
# Torricelli from Bernoulli: P0 + rho g h = P0 + 1/2 rho v^2
h = 1.8; out.append(("Torricelli", close(math.sqrt(2*(P0 + rw*g*h - P0)/rw), math.sqrt(2*g*h))))
# Example A
v2 = 2.0*(2)**2; out.append(("A v2", close(v2, 8.0)))
P2 = bern_P2(1.80e5, 2.0, 0, v2, 0); out.append(("A P2", close(P2, 1.50e5)))
out.append(("A totals", close(1.80e5 + 0.5*rw*4, 182000) and close(P2 + 0.5*rw*64, 182000)))
# Example B
v2 = 1.0*4.0/2.0; out.append(("B v2", close(v2, 2.0)))
P2 = bern_P2(3.0e5, 1.0, 0, v2, 5.0); out.append(("B P2", close(P2, 2.50e5) and close(P2, 249500, 1e-6)))
out.append(("B totals", close(3.0e5 + 500, 300500) and close(P2 + rw*g*5 + 0.5*rw*4, 300500)))
# diagram: width ratio 1.2/0.85 gives area ratio ~2
out.append(("B diagram area ratio", abs((1.2/0.85)**2 - 2.0) < 0.01))
# Example C
v = math.sqrt(2*g*1.8); t = math.sqrt(2*0.80/g); x = v*t
out.append(("C v", close(v, 5.94))); out.append(("C t", close(t, 0.404))); out.append(("C x", close(x, 2.40)))
out.append(("C check", close(2*math.sqrt(1.8*0.80), 2.40)))
out.append(("C diagram lands at 1.6+2.40", close(1.6 + 5.94*math.sqrt(2*0.8/9.8), 4.0, 2e-3)))
# Example D
dP = 0.5*ra*30**2; out.append(("D dP", close(dP, 540))); out.append(("D F", close(dP*200, 1.08e5)))
out.append(("D tonnes", abs(dP*200/g/1000 - 11) < 0.1)); out.append(("D 0.5%", abs(dP/P0*100 - 0.54) < 0.01))
# Practice
v2 = 1.2*10/4.0; P2 = bern_P2(1.5e5, 1.2, 0, v2, 0)
out.append(("(a) v2", close(v2, 3.0))); out.append(("(a) P2", close(P2, 1.46e5))); out.append(("(a) drop", close(1.5e5 - P2, 3780)))
v = math.sqrt(2*g*3.2); out.append(("(b)", close(v, 7.92)))
out.append(("(c)", close(2.0e-4*v, 1.58e-3)))
P2 = bern_P2(2.5e5, 1.5, 0, 1.5, 8.0); out.append(("(d)", close(P2, 1.72e5)))
dP = 0.5*ra*25**2; out.append(("(e) dP", close(dP, 375))); out.append(("(e) F", close(dP*150, 5.6e4)))
out.append(("(f)(i)", close(math.sqrt(2*g*2.0)/math.sqrt(2*g*0.5), 2))); out.append(("(f)(ii)", close((2*3)**2/3**2, 4)))
# (g) narrow -> wide horizontal pipe: continuity slows the water, Bernoulli then gives a HIGHER pressure
for A1, A2, v1 in ((2.0e-4, 6.0e-4, 3.0), (1.0e-4, 1.5e-4, 1.2)):
    v2 = v1*A1/A2
    P2 = bern_P2(2.0e5, v1, 0, v2, 0)
    out.append(("(g) A2/A1=%.1f: slower (v2 < v1) and P2 > P1" % (A2/A1), v2 < v1 and P2 > 2.0e5))
v = math.sqrt(2*g*1.25); t = math.sqrt(2*0.45/g); x = v*t
out.append(("(h) v", close(v, 4.95))); out.append(("(h) t", close(t, 0.303))); out.append(("(h) x", close(x, 1.50)))
out.append(("(h) check", close(2*math.sqrt(1.25*0.45), 1.50)))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
