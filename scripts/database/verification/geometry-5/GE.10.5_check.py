# GE.10.5 verification: coordinates and sympy.
import math
from sympy import sin, cos, pi, sqrt, Rational, simplify, nsimplify
s = lambda d: math.sin(math.radians(d)); c = lambda d: math.cos(math.radians(d)); t = lambda d: math.tan(math.radians(d))
ok = lambda a, b, e=1e-9: abs(a - b) < e
# special-value table (sympy exact)
tbl = {30: (Rational(1, 2), sqrt(3)/2, sqrt(3)/3), 45: (sqrt(2)/2, sqrt(2)/2, 1), 60: (sqrt(3)/2, Rational(1, 2), sqrt(3))}
print(all(simplify(sin(d*pi/180) - v[0]) == 0 and simplify(cos(d*pi/180) - v[1]) == 0 and simplify(sin(d*pi/180)/cos(d*pi/180) - v[2]) == 0 for d, v in tbl.items()))
print(simplify(sin(pi/6)**2 - Rational(1, 4)) == 0)
# Example A: A at (0,0), C at (21,0), B at (21,20)
A, C, B = (0, 0), (21, 0), (21, 20)
angA = math.atan2(20, 21); angB = math.pi/2 - angA
print(ok(math.dist(A, B), 29), ok(math.sin(angA), 20/29), ok(math.cos(angA), 21/29), ok(math.sin(angB), 21/29), ok(math.cos(angB), 20/29))
# Example B: kite
print(round(60*s(52), 1) == 47.3, round(60*c(52), 1) == 36.9, abs(47.3**2 + 36.9**2 - 3600) < 3)
# Example C
x = 14/c(35); print(round(x, 1) == 17.1, round(math.hypot(14, 14*t(35)), 1) == 17.1, round(14*c(35), 1) == 11.5)
# Example D: sin A = 5/13
Aang = math.asin(5/13); print(ok(math.cos(Aang), 12/13), ok(math.tan(Aang), 5/12), ok(math.cos(math.pi/2 - Aang), 5/13))
# Practice (a)
X = math.atan2(40, 9); print(ok(math.sin(X), 40/41), ok(math.cos(X), 9/41), ok(math.hypot(9, 40), 41))
# (b)
print(ok(s(30), c(60)), ok(c(72), s(18)), simplify(sin(pi/3) - sqrt(3)/2) == 0, simplify(cos(pi/4) - sqrt(2)/2) == 0)
# (c)(d)(e)
print(round(25*s(28), 1) == 11.7, round(25*c(28), 1) == 22.1)
print(round(10/s(63), 1) == 11.2)
print(round(7.5/c(41), 1) == 9.9)
# (f) cos B = 0.6
Bang = math.acos(0.6); print(ok(math.sin(Bang), 0.8), ok(math.tan(Bang), 4/3))
# (g) conceptual: sin35 = cos55 (checked numerically); sin < 1 for acute angles
print(ok(s(35), c(55)), all(s(d) < 1 for d in range(1, 90)))
# (h) zip line
print(round(120*s(9), 1) == 18.8, round(120*c(9), 1) == 118.5)
