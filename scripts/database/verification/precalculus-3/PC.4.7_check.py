"""PC.4.7 checks: build each model from the stated facts, then verify predictions."""
import math
import sympy as sp
pi, R = sp.pi, sp.Rational
t = sp.symbols('t', real=True)
out = []
def build(maxv, minv, period, h, kind):
    k = (maxv + minv) / 2; a = (maxv - minv) / 2; b = 2 * math.pi / period
    if kind == 'cos': return lambda x: k + a * math.cos(b * (x - h))
    if kind == '-cos': return lambda x: k - a * math.cos(b * (x - h))
    if kind == 'sin': return lambda x: k + a * math.sin(b * (x - h))
close = lambda a, b, tol=1e-9: abs(a - b) < tol
# gold: 6 rpm -> period 10 s, b = pi/5
out.append(("gold 6 rpm", 60 / 6 == 10 and close(2 * math.pi / 10, math.pi / 5)))
# Example A: diameter 60, center 34, 12 min, board at bottom
hA = build(34 + 30, 34 - 30, 12, 0, '-cos')
out.append(("A h(2)=19, h(5)=34+15sqrt3~60.0", close(hA(2), 19) and close(hA(5), 34 + 15 * math.sqrt(3)) and round(hA(5), 1) == 60.0))
ts = [i / 1000 for i in range(0, 12001)]
first49 = next(x for x in ts if hA(x) >= 49 - 1e-9)
out.append(("A first 49 at t=4", close(first49, 4, 1e-3)))
out.append(("A h(0)=4 h(6)=64", close(hA(0), 4) and close(hA(6), 64)))
# Example B: high 11.2 at 2, next low 3.6 at 8.25
per = 2 * (8.25 - 2)
DB = build(11.2, 3.6, per, 2, 'cos')
out.append(("B period 12.5, b=4pi/25", per == 12.5 and close(2 * math.pi / per, 4 * math.pi / 25)))
out.append(("B D(12)~8.6, D(8.25)=3.6", round(DB(12), 1) == 8.6 and close(DB(8.25), 3.6) and round(math.cos(8 * math.pi / 5), 3) == 0.309))
out.append(("B next high t=14.5", close(DB(14.5), 11.2)))
# Example C: pulled 5 below, released, 3 osc/s
w = 2 * math.pi * 3
dC = lambda x: -5 * math.cos(w * x)
out.append(("C omega 6pi, d(0.1)~1.55, d(1/6)=5", close(w, 6 * math.pi) and round(dC(0.1), 2) == 1.55 and close(dC(1 / 6), 5) and close(dC(0), -5)))
# Example D: data -> model 79 + 17cos(pi/6 (m-7))
data = {1: 62, 3: 71, 5: 87, 7: 96, 9: 88, 11: 70}
TD = build(max(data.values()), min(data.values()), 12, 7, 'cos')
out.append(("D k 79 amp 17", (96 + 62) / 2 == 79 and (96 - 62) / 2 == 17))
out.append(("D T(8)~93.7, T(9)=87.5, T(3)=70.5", round(TD(8), 1) == 93.7 and close(TD(9), 87.5) and close(TD(3), 70.5)))
out.append(("D residuals <= 1", all(abs(TD(m) - v) <= 1 for m, v in data.items())))
# Example D: least-squares sinusoidal regression gives (nearly) the same curve
import numpy as np
from scipy.optimize import curve_fit
mm = np.array(list(data.keys()), float); TT = np.array(list(data.values()), float)
fs = lambda z, A, B, C, D: A*np.sin(B*z + C) + D
pp, _ = curve_fit(fs, mm, TT, p0=[17, math.pi/6, -2, 79])
out.append(("D regression ~ same model", abs(abs(pp[0]) - 17) < 0.5 and abs(pp[1] - math.pi/6) < 0.02 and abs(pp[3] - 79) < 0.5 and abs(fs(8, *pp) - TD(8)) < 0.3))
# Practice (a)
ha = build(1.5 + 4, 1.5 - 4, 60 / 5, 3, 'cos')
out.append(("(a) h(7) = -0.5", close(ha(7), -0.5)))
# (b)
Lb = build(14.1, 10.2, 365, 172, 'cos')
out.append(("(b) L(80) ~ 12.1, cos term ~ -0.013", round(Lb(80), 1) == 12.1 and round(math.cos(2 * math.pi / 365 * (-92)), 3) == -0.013 and close((14.1 + 10.2) / 2, 12.15) and close((14.1 - 10.2) / 2, 1.95)))
# (c) buoy
dc = lambda x: 1.5 * math.cos(2 * math.pi / 5 * x)
out.append(("(c) period 5, freq 0.2, d(4)~0.5", 2 * 2.5 == 5 and 1 / 5 == 0.2 and round(dc(4), 1) == 0.5))
# (d) tuning fork
out.append(("(d) omega 880pi, period 1/440", sp.simplify(2 * pi * 440 - 880 * pi) == 0 and sp.periodicity(R(1, 5) * sp.sin(880 * pi * t), t) == R(1, 440)))
# (e) table
tab = {0: 18, 0.25: 21, 0.5: 24, 0.75: 21, 1: 18, 1.25: 21, 1.5: 24}
Le = lambda x: 21 - 3 * math.cos(2 * math.pi * x)
out.append(("(e) model fits table", all(close(Le(x), v) for x, v in tab.items())))
out.append(("(e) L(2.6) ~ 23.4", round(Le(2.6), 1) == 23.4))
# (f)
sol19 = sp.solveset(sp.Eq(34 - 30 * sp.cos(pi * t / 6), 19), t, sp.Interval(0, 12))
sol49 = sp.solveset(sp.Eq(34 - 30 * sp.cos(pi * t / 6), 49), t, sp.Interval(0, 12))
out.append(("(f) 19 at 2,10; 49 at 4,8", sol19 == sp.FiniteSet(2, 10) and sol49 == sp.FiniteSet(4, 8)))
# (g)
Tg = lambda m: 68 + 22 * math.sin(math.pi / 6 * (m - 4))
vals = {m: Tg(m) for m in range(1, 13)}
out.append(("(g) max 90 July, min 46 January", close(max(vals.values()), 90) and max(vals, key=vals.get) == 7 and close(min(vals.values()), 46) and min(vals, key=vals.get) == 1))
# (h) conceptual: decreasing amplitude -> not periodic (checked against Blitzer §4.8 'diminishing motion' bonus)
for n, ok in out:
    print(ok, n)
