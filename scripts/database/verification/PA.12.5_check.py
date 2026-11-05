#!/usr/bin/env python3
"""PA.12.5 Area of Circles — recompute from the statements with Decimal (pi = 3.14) and exact coefficients."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
import math
PI = D('3.14')
def rnd(x, places): return x.quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)

# Example A: r=6 -> 36pi, 113.04; check 0.75*144=108
print(6**2 == 36, PI*36 == D('113.04'), 0.75*144 == 108)
# Example B: d=10 -> r=5 -> 25pi, 78.5
print(10/2 == 5, PI*25 == D('78.50'))
# Example C: 4x6 rect + semicircle r=2: 24 + 2pi ~ 30.28
print(4*6 == 24, F(1,2)*2**2 == 2, rnd(24 + PI*2, 2) == D('30.28'))
# Example D: 49pi -> r=7, d=14; 200.96/3.14 = 64 -> r=8, d=16
print(math.isqrt(49) == 7, 2*7 == 14, D('200.96')/PI == 64, math.isqrt(64) == 8, 16 == 2*8)

# Practice
print(4**2 == 16, PI*16 == D('50.24'))                                  # (a)
print(14/2 == 7, 7**2 == 49, PI*49 == D('153.86'))                     # (b)
print(D('2.5')**2 == D('6.25'), PI*D('6.25') == D('19.625'), rnd(PI*D('6.25'),2) == D('19.63'))  # (c)
print(12/2 == 6, F(1,2)*36 == 18, PI*18 == D('56.52'))                 # (d)
print(math.isqrt(81) == 9, 18 == 2*9)                                  # (e)
print(D('28.26')/PI == 9, math.isqrt(9) == 3)                          # (f)
print(10**2 == 100, 5**2 == 25, D(100) - PI*25 == D('21.50'))          # (g)
print(8*3 == 24, D('1.5')**2 == D('2.25'), PI*D('2.25') == D('7.065'), rnd(D(24) + PI*D('2.25'), 2) == D('31.07'))  # (h)
