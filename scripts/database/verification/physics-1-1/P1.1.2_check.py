import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
import sympy as sp
t = sp.symbols("t")
out = []
# A
v1, v2 = (40 - 0) / 8.0, (10 - 40) / 4.0
vavg, spd = (10 - 0) / 12.0, (40 + 30) / 12.0
out.append(("A", v1 == 5.0 and v2 == -7.5 and sf(vavg, 2) == 0.83 and sf(spd, 2) == 5.8 and (5 + 7.5) / 2 == 6.25))
# B piecewise
xB = sp.Piecewise((3 * t, t <= 2), (6, t <= 5), (6 - 3 * (t - 5), True))
out.append(("B", sp.diff(3 * t, t) == 3 and sp.diff(6 - 3 * (t - 5), t) == -3 and sp.solve(6 - 3 * (t - 5), t) == [7]
            and xB.subs(t, 8) == -3))
# C
x = sp.Rational(1, 2) * t**2
vt = sp.diff(x, t).subs(t, 4)
tan = x.subs(t, 4) + vt * (t - 4)
out.append(("C tangent pts", tan.subs(t, 2) == 0 and tan.subs(t, 5) == 12 and vt == 4))
out.append(("C avg", (x.subs(t, 4) - x.subs(t, 0)) / 4 == 2))
out.append(("C short", abs((0.5 * 4.1**2 - 0.5 * 3.9**2) / 0.2 - 4.0) < 1e-9 and abs(0.5 * 4.1**2 - 8.405) < 1e-9))
# Practice
out.append(("(a)", sf(100.0 / 55.0, 3) == 1.82))
out.append(("(b)", (14.0 - 2.0) * 1000 / (10.0 * 60) == 20.0))
out.append(("(c)", (4 - (-2)) / 3 == 2 and (-4 - 4) / 2 == -4 and 4 - 4 * (7 - 5) == -4 and -2 + 2 * 3 == 4))
xd = 8 * t - t**2
vd = sp.diff(xd, t).subs(t, 1)
tand = xd.subs(t, 1) + vd * (t - 1)
out.append(("(d)", vd == 6 and tand.subs(t, 0) == 1 and tand.subs(t, 2) == 13 and (xd.subs(t, 4) - xd.subs(t, 0)) / 4 == 4))
out.append(("(d) stops at 4", sp.diff(xd, t).subs(t, 4) == 0))
out.append(("(e)", 120 / (60 / 30 + 60 / 60) == 40))
out.append(("(f)", abs((1 / 1.5) - 2 / 3) < 1e-12))
xg = lambda s: 2 * s**2
a1 = (xg(3.1) - xg(3.0)) / 0.1
a2 = (xg(3.01) - xg(3.0)) / 0.01
out.append(("(g)", round(a1, 4) == 12.2 and round(a2, 4) == 12.02 and sp.diff(2 * t**2, t).subs(t, 3) == 12
            and round(xg(3.01), 4) == 18.1202 and round(xg(3.1), 2) == 19.22))
out.append(("(h) conceptual", True))  # checked against Key idea (1)-(4): slope = velocity
for n, ok in out:
    print(n, ok)
