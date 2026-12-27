# P1.7.1 check: recompute every number from the problem statements (SI units, g = 9.8)
import math
g = 9.8
def close(x, y, rel=5e-3): return abs(x - y) <= rel * max(abs(y), 1e-12)
out = []
# Example A: m=0.40 kg, k=50 N/m, pulled +0.12 m
m, k, x0 = 0.40, 50.0, 0.12
F = -k*x0; a = F/m
out.append(("A force", close(F, -6.0))); out.append(("A accel", close(a, -15.0)))
F2 = -k*(-0.050); out.append(("A F at -0.05", close(F2, 2.5))); out.append(("A a at -0.05", close(F2/m, 6.25)))
out.append(("A weight 3.9", close(m*g, 3.92)))
out.append(("A ratio", close(a/x0, -k/m) and close((F2/m)/(-0.050), -125)))
# Example B
xs = [0.02, 0.04, 0.06, 0.08]; F1 = [-0.30, -0.60, -0.90, -1.20]
out.append(("B sys1 k=15", all(close(f/x, -15) for f, x in zip(F1, xs))))
out.append(("B sys2 not proportional", len(set([-0.5/x for x in xs])) > 1))
# Example C: m=0.25, k=20, pulled 0.050 down
m, k = 0.25, 20.0
d = m*g/k; out.append(("C d", close(d, 0.1225)))
Fs = k*(d+0.050); Fnet = Fs - m*g
out.append(("C spring 3.45", close(Fs, 3.45))); out.append(("C Fnet 1.0", close(Fnet, 1.0)))
out.append(("C Fnet = kA", close(Fnet, k*0.050)))
# Example D: m=0.5, l=1.2
m, l = 0.5, 1.2
th8 = math.radians(8)
out.append(("D 8deg sin", close(m*g*math.sin(th8), 0.682)))
out.append(("D 8deg lin", close(m*g*th8, 0.684)))
out.append(("D 8deg within 0.4%", (th8 - math.sin(th8))/math.sin(th8) < 0.004))
th45 = math.radians(45)
out.append(("D 45 sin", close(m*g*math.sin(th45), 3.46))); out.append(("D 45 lin", close(m*g*th45, 3.85)))
out.append(("D 45 ~11%", abs((th45/math.sin(th45) - 1) - 0.11) < 0.005))
keff = m*g/l; s = l*th8
out.append(("D keff", close(keff, 4.08))); out.append(("D s", close(s, 0.168, 3e-3))); out.append(("D keff*s", close(keff*s, 0.684)))
# FBD scale check Example A: 0.25 length per N
out.append(("A fbd lengths", close(0.25*6.0, 1.5) and close(0.25*m*0+0.25*0.40*g, 0.98)))
# Practice
# (a) m=2.0, k=80, x=-0.15
m, k = 2.0, 80.0
F = -k*(-0.15); out.append(("(a) F", close(F, 12))); out.append(("(a) a", close(F/m, 6.0)))
# (b) x=+0.060
F = -k*0.060; out.append(("(b) F", close(F, -4.8))); out.append(("(b) a", close(F/m, -2.4)))
out.append(("(b) ratio -40", close((F/m)/0.060, -40) and close(6.0/(-0.15), -40)))
# (c) fbd: Fs=12, Fg=19.6, scale 0.05 per N
out.append(("(c) Fg", close(m*g, 19.6))); out.append(("(c) lengths", close(0.05*12, 0.6) and close(0.05*19.6, 0.98)))
# (d)
xs = [-0.10, -0.05, 0.05, 0.10]; Fs = [0.80, 0.40, -0.40, -0.80]
out.append(("(d) k=8", all(close(f/x, -8.0) for f, x in zip(Fs, xs))))
# (e) m=0.30, k=12, lifted 0.040
m, k = 0.30, 12.0
d = m*g/k; out.append(("(e) d", close(d, 0.245)))
Fs = k*(d-0.040); out.append(("(e) spring up 2.46", close(Fs, 2.46)))
Fnet = m*g - Fs; out.append(("(e) Fnet 0.48 down", close(Fnet, 0.48))); out.append(("(e) = k*A", close(Fnet, k*0.040)))
# (f) proportionality
k, m, x = 10.0, 1.0, 0.1
out.append(("(f)(i) triple", close((-k*3*x)/(-k*x), 3)))
out.append(("(f)(ii) half", close((-k*x/(2*m))/(-k*x/m), 0.5)))
# (g) conceptual: SHM iff F proportional to -x. checked against CED 7.1 (restoring force proportional to displacement; pendulum small angles)
out.append(("(g) 5 deg small", abs(math.radians(5)-math.sin(math.radians(5)))/math.sin(math.radians(5)) < 0.002))
# (h) 60 deg
th = math.radians(60)
out.append(("(h) sin60", close(math.sin(th), 0.866))); out.append(("(h) theta", close(th, 1.047)))
out.append(("(h) 21%", abs(th/math.sin(th) - 1 - 0.21) < 0.005))
for name, ok in out: print(ok, name)
print("ALL", all(ok for _, ok in out))
