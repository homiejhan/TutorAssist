import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
import numpy as np
out = []
# Example A: v = 2t on [0,3], 6 on [3,5]
out.append(("A slope", (6 - 0) / (3 - 0) == 2))
area = np.trapezoid([0, 6, 6], [0, 3, 5])
out.append(("A area", abs(area - 21) < 1e-12 and 0 < area / 5 < 6))
# Example B: spring data, LSQ fit
x = np.array([0.02, 0.04, 0.06, 0.08, 0.10]); F = np.array([0.9, 2.1, 2.9, 4.1, 5.0])
k, b = np.polyfit(x, F, 1)
out.append(("B fit line", abs(k - 51) < 0.5 and abs(b + 0.06) < 0.01
            and abs((k * 0.02 + b) - 0.96) < 0.01 and abs((k * 0.10 + b) - 5.04) < 0.01))
out.append(("B slope", sf((5.04 - 0.96) / (0.10 - 0.02), 2) == 51))
out.append(("B pointwise range", 45 <= min(F / x) and max(F / x) <= 53 and 45 <= 51 <= 53))
out.append(("B mean of F/x is 49.4 (so the line does not 'average' them)", round(float(np.mean(F / x)), 1) == 49.4))
# Example C: pendulum
L = np.array([0.2, 0.4, 0.6, 0.8, 1.0]); T = np.array([0.90, 1.27, 1.55, 1.80, 2.01])
T2 = T**2
out.append(("C T^2 row", list(np.round(T2, 2)) == [0.81, 1.61, 2.40, 3.24, 4.04]))
s, c = np.polyfit(L, T2, 1)
out.append(("C fit line", abs(s * 0.2 + c - 0.80) < 0.01 and abs(s * 1.0 + c - 4.04) < 0.01))
slope = (4.04 - 0.80) / (1.00 - 0.20)
out.append(("C slope", sf(slope, 3) == 4.05))
gC = 4 * math.pi**2 / slope
out.append(("C g", sf(gC, 3) == 9.75 and abs(gC - 9.8) / 9.8 < 0.01))
# data consistent with g = 9.8 (T within 0.01 s of ideal)
out.append(("C data sane", np.all(abs(2 * np.pi * np.sqrt(L / 9.8) - T) < 0.01)))
# Practice
out.append(("(a)", (10 - 2) / (4 - 0) == 2))
out.append(("(b)", (0 - 8) / (4 - 0) == -2 and 0.5 * 4 * 8 == 16))
out.append(("(c)", sf(3.0 * 4.0, 2) == 12))
# (d) checked against the equations: K=(m/2)v^2, a=F*(1/m), v^2=(2a)dx
import sympy as sp
m_, v_, F_, a_, dx = sp.symbols("m v F a dx", positive=True)
u = sp.Symbol("u")
out.append(("(d)", sp.simplify((m_ * v_**2 / 2).subs(v_**2, u).diff(u) - m_ / 2) == 0))
h = np.array([0.50, 1.00, 1.50, 2.00]); t = np.array([0.32, 0.45, 0.55, 0.64])
t2 = t**2
out.append(("(e) t^2 row", list(np.round(t2, 4)) == [0.1024, 0.2025, 0.3025, 0.4096]))
se, ce = np.polyfit(t2, h, 1)
s0 = np.sum(h * t2) / np.sum(t2**2)  # through origin
out.append(("(e) slope", sf(se, 2) == 4.9 and sf(s0, 2) == 4.9 and sf(2.00 / 0.4096, 2) == 4.9))
out.append(("(e) g", sf(2 * 4.9, 2) == 9.8 and 9.6 <= 2 * se <= 10.0))
# (e) slope read from two points ON the best-fit line, not from a data point
out.append(("(e) best-fit line through ~(0, 0.01) and ~(0.40, 1.96)", abs(ce - 0.01) < 0.005 and abs(se * 0.40 + ce - 1.96) < 0.005))
out.append(("(e) two-point slope 1.95/0.40 ~ 4.9; LSQ 4.89, g 9.79", sf((1.96 - 0.01) / 0.40, 2) == 4.9
            and round(se, 2) == 4.89 and round(2 * se, 2) == 9.79))
# (f) T vs L concave down: second differences of sqrt negative -> checked against T = 2 pi sqrt(L/g)
Tid = 2 * np.pi * np.sqrt(L / 9.8)
out.append(("(f)", np.all(np.diff(Tid, 2) < 0)))
out.append(("(g)", abs((4 * math.pi**2 / (9.8 / 6)) / (4 * math.pi**2 / 9.8) - 6) < 1e-12))
out.append(("(h)", 10 / 0.25 == 40 and 0.5 * 0.25 * 10 == 1.25))
for n, ok in out:
    print(n, ok)
