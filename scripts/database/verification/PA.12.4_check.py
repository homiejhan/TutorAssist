#!/usr/bin/env python3
"""PA.12.4 Circles and Circumference — recompute from the statements with Decimal (pi = 3.14) and exact pi."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
import math
PI = D('3.14')
def rnd(x, places): return x.quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)

# Example A: d = 26 -> 26pi, 3.14*26 = 81.64 -> 81.6
print(PI*26 == D('81.64'), rnd(PI*26, 1) == D('81.6'), 3*26 < 81.6)
# Example B: r = 4.5 -> 9pi, 28.26
print(2*D('4.5') == 9, PI*9 == D('28.26'))
# Example C: C = 15.7 -> d = 5, r = 2.5; C = 20pi -> d = 20, r = 10
print(D('15.7')/PI == 5, D('15.7')/PI/2 == D('2.5'), F(20)/2 == 10)
# Example D: d = 0.7, 220 m: C = 2.198, 220/2.198 ~ 100.09; with 22/7: 2.2, 100
print(PI*D('0.7') == D('2.198'), abs(float(D(220)/D('2.198')) - 100.09) < 0.005, F(22,7)*F(7,10) == F(11,5), 220/F(11,5) == 100)

# Practice (exact coefficient of pi, and 3.14 approximation to the hundredth)
print(PI*10 == D('31.40'))                     # (a) 10pi
print(2*7 == 14, PI*14 == D('43.96'))           # (b) 14pi
print(PI*D('3.5') == D('10.99'))                # (c) 3.5pi
print(2*D('1.25') == D('2.5'), PI*D('2.5') == D('7.85'))   # (d) 2.5pi
print(12 == 12, 12/2 == 6)                      # (e) d=12, r=6
print(D('50.24')/PI == 16, 16/2 == 8)           # (f)
C = PI*D('0.8'); print(C == D('2.512'), abs(float(D(150)/C) - 59.7) < 0.05, round(150/float(C)) == 60)  # (g)
circ = 2*math.pi*5; print(abs(circ - 31.4) < 0.02, 4*8 == 32, 32 > circ, round(32 - 31.4, 1) == 0.6)  # (h)
