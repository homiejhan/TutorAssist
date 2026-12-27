#!/usr/bin/env python3
"""PA.13.2 Volume of Cylinders — recompute from the statements (Decimal with pi = 3.14; exact pi coefficients as Fractions)."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
import math
PI = D('3.14')
def coef(r, h): return F(r)**2 * F(h)          # coefficient of pi
def rnd(x, p): return x.quantize(D(1).scaleb(-p), rounding=ROUND_HALF_UP)

# Example A: r=4, h=10 -> 160pi, 502.4; box check 0.75*640 = 480
print(coef(4,10) == 160, PI*160 == D('502.4'), 0.75*8*8*10 == 480)
# Example B: d=6 -> r=3, h=8 -> 72pi, 226.08; 288pi wrong
print(coef(3,8) == 72, PI*72 == D('226.08'), coef(6,8) == 288, 6*6*8 == 288)
# Example C: (i) 150pi / 25pi = 6 ; (ii) 452.16/(3.14*4) = 36 -> 6
print(F(150,25) == 6, D('452.16')/(PI*4) == 36, math.isqrt(36) == 6, PI*36*4 == D('452.16'))
# Example D: 108pi vs 112pi, diff 4pi = 12.56
print(coef(3,12) == 108, coef(4,7) == 112, PI*4 == D('12.56'), F(16,9) > F(12,7))

# Practice
print(coef(2,9) == 36, PI*36 == D('113.04'))                       # (a)
print(coef(5,3) == 75, PI*75 == D('235.50'))                       # (b)
print(coef('1.5',4) == 9, PI*9 == D('28.26'))                      # (c)
print(F(200,25) == 8)                                              # (d)
print(D('1004.8')/(PI*5) == 64, math.isqrt(64) == 8, PI*64*5 == D('1004.8'))   # (e)
print(coef(3,8) == 72, coef(4,5) == 80, PI*8 == D('25.12'))         # (f)
print(coef('3.5',12) == 147, PI*147 == D('461.58'), round(float(PI*147)) == 462, 462 < 500)   # (g)
print(coef(2,5) == 20, coef(4,5) == 80, coef(2,10) == 40, PI*80 == D('251.2'))   # (h)
