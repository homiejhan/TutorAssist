#!/usr/bin/env python3
"""PA.12.1 Perimeter and Area of Rectangles — recompute every example and answer from the statements."""
from fractions import Fraction as F
import math

def P_rect(l, w): return 2*l + 2*w
def A_rect(l, w): return l*w

# Example A: 12 by 7
print(P_rect(12, 7) == 38, A_rect(12, 7) == 84)
# Example B: L-shape A(0,0) B(10,0) C(10,4) D(6,4) E(6,7) F(0,7)
pts = [(0,0),(10,0),(10,4),(6,4),(6,7),(0,7)]
per = sum(math.dist(pts[i], pts[(i+1)%6]) for i in range(6))
print(per == 34, 10-4 == 6, 4+3 == 7)
# Example C: P=50, l=16 -> w=9
print((50 - 2*16)/2 == 9)
# Example D: s^2=196 -> 14, P=56
print(math.isqrt(196) == 14, 4*14 == 56)

# Practice
print(P_rect(15, 9) == 48, A_rect(15, 9) == 135)                       # (a)
print(F('7.2') + F('9.5') + F('11.3') == 28)                              # (c)
pts = [(0,0),(12,0),(12,5),(7,5),(7,9),(0,9)]
per = sum(math.dist(pts[i], pts[(i+1)%6]) for i in range(6))
print(per == 42, 12-5 == 7, 5+4 == 9)                                     # (d)
print((64 - 2*13)/2 == 19)                                                # (e)
print(F(126, 14) == 9)                                                    # (f)
print(F('2.25') == F('1.5')**2, 4*F('1.5') == 6)                          # (g)
print(P_rect(18, F('12.5')) == 61, 61*F('4.50') == F('274.50'), A_rect(18, F('12.5')) == 225)  # (h)
