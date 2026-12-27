from fractions import Fraction as F
from sympy import expand, symbols, limit, sqrt, Rational, Abs, diff, nsimplify
import math
x, h = symbols('x h')
out = []
# Example A
W = {0: 120, 2: 112, 5: 103, 9: 95, 12: 91}
out.append(F(W[9] - W[5], 9 - 5) == -2)
e = F(W[9] - W[2], 9 - 2)
out.append(e == F(-17, 7) and round(float(e), 2) == -2.43)
# Example B
f = lambda t: t**3
out.append(abs((f(1.1) - f(1)) / 0.1 - 3.31) < 1e-9 and abs((f(1.1) - f(0.9)) / 0.2 - 3.01) < 1e-9)
out.append(limit(((1 + h)**3 - 1) / h, h, 0) == 3)
# Example C
nd = (math.sqrt(4.001) - math.sqrt(3.999)) / 0.002
out.append(abs(nd - 0.25) < 1e-6 and abs(math.sqrt(4.001) - 2.000250) < 1e-6 and abs(math.sqrt(3.999) - 1.999750) < 1e-6)
g = lambda t: abs(t - 2)
out.append(abs((g(2.001) - g(1.999)) / 0.002) < 1e-9)
out.append(limit(Abs(h) / h, h, 0, '+') == 1 and limit(Abs(h) / h, h, 0, '-') == -1)
# Example D: f = 4 - x^2/4, tangent at 2 is y = -x + 5; grid points (0,5),(5,0) on tangent
fD = 4 - x**2 / 4
m = limit((fD.subs(x, 2 + h) - fD.subs(x, 2)) / h, h, 0)
out.append(expand(fD.subs(x, 2 + h) - 3) == -h - h**2/4 and fD.subs(x, 2) == 3 and m == -1 and (-0 + 5) == 5 and (-5 + 5) == 0)
# Practice
T = {0: 350, 4: 290, 10: 220, 15: 180, 20: 152}
out.append(F(T[15] - T[10], 5) == -8)                                  # (a)
out.append(F(T[20] - T[10], 10) == F(-68, 10))                         # (b)
one = (1/2.1 - 0.5) / 0.1; sym = (1/2.1 - 1/1.9) / 0.2                 # (c)
out.append(round(one, 4) == -0.2381 and round(sym, 4) == -0.2506
           and abs(sym + 0.25) < abs(one + 0.25)
           and round(abs(sym + 0.25), 4) == 0.0006 and round(abs(one + 0.25), 4) == 0.0119)
out.append(limit((1/(2 + h) - Rational(1, 2)) / h, h, 0) == Rational(-1, 4))
fd = lambda t: t**3 - 2*t                                             # (d) exact decimals
a1 = F(1001, 1000)**3 - 2*F(1001, 1000); a0 = F(999, 1000)**3 - 2*F(999, 1000)
out.append(a1 == F(-998996999, 10**9) and a0 == F(-1000997001, 10**9)
           and (a1 - a0) / F(2, 1000) == F(1000001, 1000000) and diff(x**3 - 2*x, x).subs(x, 1) == 1)
fe = 6 / x                                                             # (e)
me = limit((fe.subs(x, 2 + h) - 3) / h, h, 0)
out.append(fe.subs(x, 2) == 3 and me == Rational(-3, 2) and -1.5*0 + 6 == 6 and -1.5*4 + 6 == 0)
out.append(abs((abs(-1 + 0.001 + 1) - abs(-1 - 0.001 + 1)) / 0.002) < 1e-12)  # (f)
d = {0: 0, 3: 21, 5: 40, 8: 75, 10: 100}                               # (g)
v = F(d[8] - d[5], 3)
out.append(v == F(35, 3) and round(float(v), 1) == 11.7)
for i, val in enumerate(out, 1):
    print(i, bool(val))
