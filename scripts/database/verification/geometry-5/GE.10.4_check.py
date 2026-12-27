# GE.10.4 verification: build triangles from coordinates and recompute ratios / sides.
import math
from sympy import sqrt, tan, pi, simplify, Rational
t = lambda d: math.tan(math.radians(d))
ok = lambda a, b, e=1e-9: abs(a - b) < e
# Figure: B1,B2,B3 on the 35-degree ray; opposite/adjacent all 0.700
print(all(ok(y / x, t(35), 1e-4) for x, y in [(3, 2.1006), (5, 3.501), (7, 4.9015)]), round(t(35), 3) == 0.700)
# slope figure P(1,1) Q(5,4)
print(ok((4 - 1) / (5 - 1), 0.75))
# Example A: legs 8 (opposite A), 15
A = math.atan2(8, 15); print(ok(math.tan(A), 8/15), ok(1/math.tan(A), 15/8), ok(math.hypot(8, 15), 17))
# Example B: 40 m, 32 deg -> opposite
print(round(40 * t(32), 1) == 25.0)
# Example C: angle P = 58, opposite 12 -> adjacent; recompute via coordinates: point Q on ray at 58 deg with y = 12
x = 12 / t(58); Qx, Qy = x, 12
print(ok(math.degrees(math.atan2(Qy, Qx)), 58), round(x, 1) == 7.5, round(12 * t(32), 1) == 7.5)
# Example D: slope tan 60 = sqrt3; (2, 2+sqrt3) at distance 2 from (1,2)
print(simplify(tan(pi/3) - sqrt(3)) == 0, ok(math.dist((1, 2), (2, 2 + math.sqrt(3))), 2))
# Practice
print(ok(21/20, math.tan(math.atan2(21, 20))), ok(math.hypot(20, 21), 29))         # (a)
print(simplify(5 * tan(pi/3) - 5*sqrt(3)) == 0, simplify(4 / tan(pi/6) - 4*sqrt(3)) == 0, simplify(7 * tan(pi/4) - 7) == 0)  # (b)
print(round(25 * t(40), 1) == 21.0)                                                 # (c)
print(round(18 / t(67), 1) == 7.6, round(18 * t(23), 1) == 7.6)                      # (d)
BC = 12 * 0.75; print(BC == 9, math.hypot(9, 12) == 15)                              # (e)
print(round(10 * t(50), 1) == 11.9, round(10 * 4.77 / 4, 1) == 11.9)                 # (f)
m = t(45); b = 3 - m * (-1); print(ok(m, 1), ok(b, 4))                               # (g)
print(round(t(6), 3) == 0.105, t(6) > 1/12)                                          # (h)
# mistake box: tan(32 rad)
print(round(math.tan(32), 3) == 0.661, round(t(32), 3) == 0.625)
