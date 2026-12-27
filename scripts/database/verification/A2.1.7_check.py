"""A2.1.7 check — piecewise functions, |expr| piecewise, floor. Definitions checked
against Blakely-ACA §9.5 (piecewise definition, greatest integer definition, |x| algebraic)."""
import math
from fractions import Fraction as F
import sympy as sp
x = sp.symbols('x', real=True)
res = []
# Key idea / Example A
f = lambda t: t**2 - 1 if t < -1 else (2 * t + 3 if t < 2 else 5)
res.append(("ExA", [f(-3), f(-1), f(1.5), f(2), f(4)] == [8, 1, 6, 5, 5]))
# Example B
g = lambda t: 2 * t + 4 if t < -1 else (t**2 - 3 if t <= 2 else None)
vals = [g(F(k, 100)) for k in range(-1000, 201)]
par = [g(F(k, 100)) for k in range(-100, 201)]
res.append(("ExB", g(-1) == -2 and g(-2) == 0 and g(2) == 1 and 2 * (-1) + 4 == 2 and min(par) == -3 and max(par) == 1 and max(vals) < 2 and g(F(-101, 100)) == F(198, 100)))
# Example C
res.append(("ExC i", sp.solve(2 * x - 6, x) == [3] and abs(2 * 1 - 6) == -2 * 1 + 6 and abs(2 * 5 - 6) == 2 * 5 - 6))
res.append(("ExC ii", F(4 - 1, 0 + 3) == 1 and (0 + 4) == 4 and (-3 + 4) == 1 and (0 - 1) == -1 and (3 - 1) == 2))
# Example D
res.append(("ExD", [math.floor(3.7), math.floor(-1.2), math.floor(5)] == [3, -2, 5]))
# Practice
fa = lambda t: 3 * t + 1 if t < 1 else (4 if t < 3 else t**2 - 5)
res.append(("(a)", [fa(-2), fa(1), fa(2.5), fa(3), fa(5)] == [-5, 4, 4, 4, 20]))
gb = lambda t: t + 3 if t < -1 else (-2 * t if t <= 2 else None)
vb = [gb(F(k, 100)) for k in range(-1000, 201)]
seg = [gb(F(k, 100)) for k in range(-100, 201)]
res.append(("(b)", (-1 + 3) == 2 == -2 * (-1) and gb(2) == -4 and min(seg) == -4 and max(seg) == 2 and max(vb) == 2 and gb(-1) == 2))
res.append(("(c)", sp.solve(7 - 2 * x, x) == [sp.Rational(7, 2)] and abs(7 - 2 * 5) == 2 * 5 - 7 == 3 and abs(7 - 2 * 0) == 7 - 0
            and all(abs(7 - 2 * t) == ((2 * t - 7) if t >= sp.Rational(7, 2) else (7 - 2 * t)) for t in [sp.Rational(k, 4) for k in range(-20, 41)])))
res.append(("(d)", F(1 - (-2), -1 - (-4)) == 1 and (-4 + 2) == -2 and (-1 + 2) == 1 and F(-1 - 2, 5 - 2) == -1 and (-2 + 4) == 2 and (-5 + 4) == -1))
res.append(("(e)", [math.floor(6.8), math.floor(-5.5), math.floor(-4), math.floor(3.02)] == [6, -6, -4, 3] and all(math.floor(t) == 4 for t in [4, 4.5, 4.999]) and math.floor(5) != 4))
C = lambda gg: 20 if gg <= 2 else 20 + 8 * (gg - 2)
res.append(("(f)", C(1.5) == 20 and C(5) == 44 and C(2) == 20 and 20 + 8 * (2 - 2) == 20))
T = lambda d: math.floor(d / 10)
res.append(("(g)", [T(45), T(120), T(9.99)] == [4, 12, 0] and T(39.99) == 3 and T(30) == 3))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
