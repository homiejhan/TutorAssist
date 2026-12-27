#!/usr/bin/env python3
"""A1.4.4 — recompute every table value, graph point and answer-key answer from the rule."""
import re
import sympy as sp
from sympy import Rational as Q
from pathlib import Path

F = Path("tutorassist/template/database/algebra-1/04-relations-and-functions/A1.4.4_graphing-functions.txt")
text = F.read_text()
x = sp.symbols("x")

checks = []
# Example A: x + 2y = 4 -> y = -x/2 + 2; table values; plotted points
yA = sp.solve(sp.Eq(x + 2 * sp.Symbol("y"), 4), sp.Symbol("y"))[0]
checks.append(("ExA solve for y", sp.simplify(yA - (-x / 2 + 2)) == 0))
tabA = {-4: 4, -2: 3, 0: 2, 2: 1, 4: 0}
checks.append(("ExA table", all(yA.subs(x, k) == v for k, v in tabA.items())))
checks.append(("ExA points in figure", "points (-4, 4) (-2, 3) (0, 2) (2, 1) (4, 0)" in text))
checks.append(("ExA checks", -4 + 2 * 4 == 4 and 4 + 2 * 0 == 4))
# Example B tables and plotted points
fB = 2 * x - 3
gB = x**2 - 1
checks.append(("ExB f table", [fB.subs(x, k) for k in (-2, -1, 0, 1, 2)] == [-7, -5, -3, -1, 1]))
checks.append(("ExB g table", [gB.subs(x, k) for k in (-2, -1, 0, 1, 2)] == [3, 0, -1, 0, 3]))
checks.append(("ExB figure points", "points (-2, -7) (-1, -5) (0, -3) (1, -1) (2, 1)" in text and "points (-2, 3) (-1, 0) (0, -1) (1, 0) (2, 3)" in text))
checks.append(("ExB check points", fB.subs(x, 3) == 3 and gB.subs(x, 3) == 8))
# Example C: y = 40 - 5x; empty at x = 8; y=15 at x=5
yC = 40 - 5 * x
checks.append(("ExC empty at 8", sp.solve(yC, x) == [8]))
checks.append(("ExC range 0..40", yC.subs(x, 0) == 40 and yC.subs(x, 8) == 0))
checks.append(("ExC points", yC.subs(x, 4) == 20 and yC.subs(x, 2) == 30))
checks.append(("ExC y=15 at x=5", sp.solve(sp.Eq(yC, 15), x) == [5]))
checks.append(("ExC figure dashed lines at (5,15)", "segment (5, 0) to (5, 15)" in text and "segment (0, 15) to (5, 15)" in text))
# Practice (a): 2x + y = 5 -> y = 5 - 2x
ya = 5 - 2 * x
checks.append(("(a) table", [ya.subs(x, k) for k in (-1, 0, 1, 2, 3)] == [7, 5, 3, 1, -1]))
checks.append(("(a) key figure points", "points (-1, 7) (0, 5) (1, 3) (2, 1) (3, -1)" in text))
checks.append(("(a) check", 2 * 3 + (-1) == 5))
# (b)(i) f = -x/2 + 1 ; (ii) |x| - 3
fb = -x / 2 + 1
checks.append(("(b)(i) table", [fb.subs(x, k) for k in (-4, -2, 0, 2, 4)] == [3, 2, 1, 0, -1] and fb.subs(x, 6) == -2))
gb = sp.Abs(x) - 3
checks.append(("(b)(ii) table", [gb.subs(x, k) for k in range(-3, 4)] == [0, -1, -2, -3, -2, -1, 0] and gb.subs(x, 5) == 2))
checks.append(("(b) key figures", "y = -0.5x + 1" in text and "y = abs(x) - 3" in text))
# (c) f = x/2 - 1: f(4) = 1; f(x)=0 at x=2; figure plots 0.5x - 1
fc = x / 2 - 1
checks.append(("(c) f(4)=1, zero at 2", fc.subs(x, 4) == 1 and sp.solve(fc, x) == [2] and "y = 0.5x - 1" in text))
# (d) f = 12x, D = {0..5}, R
checks.append(("(d) range", [12 * k for k in range(6)] == [0, 12, 24, 36, 48, 60]))
# (e) y = 120 - 8x: empty at 15; y = 60 at 7.5; listed points
ye = 120 - 8 * x
checks.append(("(e) domain end 15", sp.solve(ye, x) == [15]))
checks.append(("(e) 60 L at 7.5 min", sp.solve(sp.Eq(ye, 60), x) == [Q(15, 2)]))
checks.append(("(e) plotted points", ye.subs(x, 5) == 80 and ye.subs(x, 10) == 40))
# (f) (-3, 3) on y = x^2 + 2x
checks.append(("(f) (-3)^2 + 2(-3) = 9 - 6 = 3", (-3) ** 2 + 2 * (-3) == 3 and (-3) ** 2 == 9))
checks.append(("Ex B check (3, 8) on y = x^2 - 1", 3 ** 2 - 1 == 8))
# three-step method, check-a-point advice, reading-a-graph procedure and reasonable domain/range checked against
# Holt-A1 §3-4 pp. 186–189 and §3-3 Example 5 p. 182

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
