import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import Q, sf, same, M, S, MPS, MPS2
import sympy as sp
T = sp.symbols("t")
out = []
# Example A
v0, v, a = 25 * MPS, 0 * MPS, -5.0 * MPS2
dx = (v**2 - v0**2) / (2 * a)
t = (v - v0) / a
out.append(("A", same(dx, 62.5 * M) and same(t, 5.0 * S) and same(0.5 * (v0 + v) * t, 62.5 * M)))
# Example B
sols = sp.solve(sp.Eq(48, 4.0 * T + 0.25 * T**2), T)
pos = [s for s in sols if s > 0]
out.append(("B roots", len(pos) == 1 and abs(pos[0] - 8) < 1e-9 and any(abs(s + 24) < 1e-9 for s in sols)))
out.append(("B check", 4.0 + 0.5 * 8 == 8.0 and 0.5 * (4 + 8) * 8 == 48))
# Example C
v1 = 6.0 * 4.0; dx1 = 0.5 * 6.0 * 16; dx2 = (0 - v1**2) / (2 * -8.0); t2 = (0 - v1) / -8.0
out.append(("C", v1 == 24 and dx1 == 48 and dx2 == 36 and t2 == 3 and dx1 + dx2 == 84 == 0.5 * 7 * 24))
# (a)
out.append(("(a)", 80**2 / (2 * 4.0) == 800 and 80 / 4.0 == 20))
# (b)
out.append(("(b)", (0 - 9) / (2 * -1.5) == 3.0 and (0 - 3.0) / -1.5 == 2.0))
# (c)
ac = (30**2 - 12**2) / (2 * 84)
out.append(("(c)", ac == 4.5 and (30 - 12) / ac == 4.0 and 0.5 * (12 + 30) * 4 == 84))
# (d)
sd = [s for s in sp.solve(sp.Eq(60, 2.0 * T + 0.6 * T**2), T) if s > 0][0]
vd = 2.0 + 1.2 * float(sd)
out.append(("(d)", sf(float(sd), 3) == 8.47 and sf(vd, 3) == 12.2 and abs(vd - math.sqrt(4 + 2 * 1.2 * 60)) < 1e-9
            and abs(2.0**2 + 4 * 0.6 * 60 - 148) < 1e-9))
# (e)
d1 = 0.5 * 2.0 * 5.0**2; vv = 2.0 * 5.0; d2 = vv * 5.0 + 0.5 * (-2.0) * 5.0**2; vend = vv - 2.0 * 5.0
abar = (vend - 0) / 10.0
# independent: area under the v-t graph (a triangle 10 s wide, 10 m/s tall), and a fine time-step sum
tri = 0.5 * 10.0 * vv
vt = lambda tt: 2.0 * tt if tt <= 5.0 else vv - 2.0 * (tt - 5.0)
num = sum(vt((k + 0.5) * 1e-4) for k in range(100000)) * 1e-4
out.append(("(e)", d1 == 25 and d2 == 25 and vend == 0 and abar == 0 and d1 + d2 == 50 and tri == 50 and abs(num - 50) < 1e-6
            and min(vt(k * 0.01) for k in range(1001)) >= 0))
# (f)
abs_a = 15**2 / (2 * 18)
out.append(("(f)", abs(30**2 / (2 * abs_a) - 72) < 1e-9))
# (g)
vg = 0.8 * 15; g1 = 0.5 * 0.8 * 225; g2 = vg * 60; g3 = (0 - vg**2) / (2 * -1.2)
out.append(("(g)", abs(vg - 12) < 1e-9 and abs(g1 - 90) < 1e-9 and abs(g2 - 720) < 1e-9 and abs(g3 - 60) < 1e-9 and abs(g1 + g2 + g3 - 870) < 1e-9))
# (h)
th = [s for s in sp.solve(sp.Eq(24 * T, 1.5 * T**2), T) if s > 0][0]
out.append(("(h)", abs(th - 16) < 1e-9 and abs(24 * th - 384) < 1e-9 and abs(3.0 * th - 48) < 1e-9))
for n, ok in out:
    print(n, ok)
