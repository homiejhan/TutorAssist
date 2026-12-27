import math
import numpy as np
out = []
out.append(("A", 1.5 + 20 == 21.5 and -1.5 + 20 == 18.5))
vPQ = 28 - 22; t = 30 / vPQ
out.append(("B", vPQ == 6 and t == 5.0 and -30 + 28 * t == 22 * t == 110))
v = math.hypot(4.0, 3.0); ang = math.degrees(math.atan(3 / 4)); tc = 120 / 4.0; drift = 3.0 * tc
out.append(("C", v == 5.0 and round(ang) == 37 and tc == 30 and drift == 90 and math.hypot(120, 90) / tc == v))
out.append(("(a)", abs(1.5 + 1.2 - 2.7) < 1e-12 and abs(-1.5 + 1.2 + 0.3) < 1e-12))
out.append(("(b)", abs(54 / 2.7 - 20) < 1e-9 and abs(54 / 0.3 - 180) < 1e-9))
out.append(("(c)", -20 - 30 == -50 and 2000 / 50 == 40))
rain = np.array([0, -8.0]); car = np.array([6.0, 0])
rel = rain - car
out.append(("(d)", np.allclose(rel, [-6, -8]) and math.hypot(*rel) == 10 and round(math.degrees(math.atan(6 / 8))) == 37))
out.append(("(e)", 60 / 1.5 == 40 and abs(0.8 * 40 - 32) < 1e-9 and round(math.hypot(1.5, 0.8), 1) == 1.7))
th = math.degrees(math.asin(50 / 200)); vg = math.sqrt(200**2 - 50**2)
# check: heading vector + wind is due north
hv = np.array([-200 * math.sin(math.radians(th)), 200 * math.cos(math.radians(th))]) + np.array([50, 0])
out.append(("(f)", round(th) == 14 and round(vg) == 194 and abs(hv[0]) < 1e-9 and abs(hv[1] - vg) < 1e-9))
# (g) same acceleration: velocities in two frames differ by a constant
vT = np.array([0, 0]) + np.array([[0, -9.8 * k] for k in range(3)]); u = np.array([15.0, 0])
vG = vT + u
out.append(("(g)", np.allclose(np.diff(vT, axis=0), np.diff(vG, axis=0))))
out.append(("(h)", 60 / 1.5 == 40 and abs((1.6 * 40) / (0.8 * 40) - 2) < 1e-12))
for n, ok in out:
    print(n, ok)
