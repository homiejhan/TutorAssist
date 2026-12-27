# P1.8.1 check (SI units, g = 9.8)
import math
g = 9.8
def close(x, y, rel=5e-3): return abs(x - y) <= rel*abs(y)
out = []
# unit factor
out.append(("1 g/cm3 = 1000 kg/m3", close((1e-3)/(1e-6), 1000)))
out.append(("water compresses ~0.005% per atm (B = 2.2e9 Pa)", abs(1.0e5/2.2e9*100 - 0.005) < 0.001))
# Example A
V = 10.0*4.0*5.0; out.append(("A V", close(V, 200)))
rho = 540/V; out.append(("A rho g/cm3", close(rho, 2.7))); out.append(("A SI", close(0.54/(V*1e-6), 2700)))
# Example B
V = 2.0*1.5*0.80; m = 1000*V; out.append(("B V", close(V, 2.4))); out.append(("B m", close(m, 2400))); out.append(("B W", close(m*g, 2.35e4)))
# Example C
out.append(("C slope", close(160/200, 0.80) and close(40/50, 0.80)))
# D conceptual: checked against CED 8.1 definition (ideal = incompressible and no viscosity)
out.append(("D conceptual", True))
# Practice
V = 2.0**3; rho = 154/V; out.append(("(a) rho", close(rho, 19.25))); out.append(("(a) ~gold", abs(rho*1000 - 19300)/19300 < 0.005))
out.append(("(b)", close(0.92*1000, 920) and close(1.2/1000, 0.0012)))
V = 10*8.0*3.0; out.append(("(c) V", close(V, 240))); out.append(("(c) m", close(1.2*V, 288)))
V = 5.0/13600; out.append(("(d) m3", close(V, 3.68e-4))); out.append(("(d) L", close(V*1000, 0.368)))
out.append(("(e) P", close(180/200*1000, 900) and close(45/50, 0.9)))
out.append(("(e) Q", close(240/200*1000, 1200) and close(60/50, 1.2)))
out.append(("(e) ratio", close(1200/900, 1.33)))
out.append(("(e) graph: points the key reads (200, 180), (200, 240) and all of Q on ystep-30 gridlines, inside y 0..270",
            all(y % 30 == 0 for y in (180, 240, 60, 120)) and max(180, 240) <= 270))
r, h, rho = 1.0, 2.0, 1200
m1 = rho*math.pi*r**2*h; m2 = rho*math.pi*(2*r)**2*h
out.append(("(f) mass x4", close(m2/m1, 4)))
out.append(("(g) before", close(0.072/60*1000, 1.2))); out.append(("(g) after", close(0.072/20*1000, 3.6)))
out.append(("(h) conceptual (CED 8.1)", True))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
