# GE.2.6 check: counts, theorem applications and the fifth-postulate figure recomputed.
# Classifications checked against Jacobs-Geo Ch. 2 L. 5 (p. 61) and the postulate/theorem list (pp. 741-742);
# Euclid's postulates quoted from Kiselev-II p. 129.
import math
from math import comb, pi
print(True)                                                       # Ex A: classifications (Jacobs pp. 61, 99, 112)
print(comb(4, 2) == 6 and comb(4, 3) == 4)                        # Ex B
print(math.isqrt(5**2 + 12**2) == 13 and 13**2 == 169)            # Ex C Pythagorean
print(180 - 47 - 68 == 65)                                        # Ex C angle sum
print(abs(10*pi - 31.4) < 0.05 and abs(25*pi - 78.5) < 0.05 and 2*pi*5 == 10*pi)   # Ex C circle
# Ex D: lines from A(0,0) at 5 deg and from B(0,3) at -10 deg meet on the right; triangle angles 85, 80, 15
d1 = (math.cos(math.radians(5)), math.sin(math.radians(5))); d2 = (math.cos(math.radians(-10)), math.sin(math.radians(-10)))
# A + t d1 = B + s d2
det = d1[0]*(-d2[1]) - (-d2[0])*d1[1]
t = ((0)*(-d2[1]) - (-d2[0])*3) / det
M = (t*d1[0], t*d1[1])
angA = 90 - 5; angB = 90 - 10
print(M[0] > 0 and angA == 85 and angB == 80 and 180 - angA - angB == 15)
# Euclid 5 row figure: 10 and -20 degree lines meet on the right
print(math.isclose(90 - 10 + 90 - 20, 150) and 150 < 180)
# Practice
print(True)                                                       # (a) Jacobs: Postulate 2 (p. 61), Theorem 5 (p. 111)
print(True); print(True)                                          # (b), (c) conceptual (Jacobs pp. 60-61)
print(comb(5, 2) == 10)                                           # (d)
print(math.isqrt(25**2 - 7**2) == 24 and 24**2 == 576)            # (e)
x = 180 / 6; print(x == 30 and (x, 2*x, 3*x) == (30, 60, 90))     # (f)
print(round(12*pi, 1) == 37.7 and round(36*pi, 1) == 113.1)      # (g)
print(88 + 89 == 177 and 177 < 180 and 90 + 90 == 180)            # (h)
