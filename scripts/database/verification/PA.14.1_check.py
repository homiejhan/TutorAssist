#!/usr/bin/env python3
"""PA.14.1 The Pythagorean Theorem — recompute from the statements."""
import math
from fractions import Fraction as F
def hyp(a,b): return math.sqrt(a*a+b*b)
def leg(c,a): return math.sqrt(c*c-a*a)
def triple(a,b,c): return a*a+b*b == c*c

print(triple(3,4,5))                                             # key idea figure 3-4-5
print(hyp(6,8) == 10, 36+64 == 100)                              # Example A
print(leg(13,5) == 12, 169-25 == 144)                            # Example B
print(16+49 == 65, round(hyp(4,7),1) == 8.1, 8.1**2 > 65 > 8.0**2, abs(8.06**2 - 64.9636) < 1e-9)   # Example C
print(triple(9,40,41), 81+1600 == 1681, hyp(15,20) == 25, 225+400 == 625)   # Example D

print(hyp(12,9) == 15, 144+81 == 225)                            # (a)
print(hyp(7,24) == 25, 49+576 == 625)                            # (b)
print(leg(17,8) == 15, 289-64 == 225)                            # (c)
print(25+81 == 106, round(hyp(5,9),1) == 10.3, abs(10.3**2 - 106.09) < 1e-9)   # (e)
print(121-36 == 85, round(leg(11,6),1) == 9.2, abs(9.2**2-84.64) < 1e-9, abs(9.3**2-86.49) < 1e-9)   # (f)
print(triple(10,24,26), not triple(6,9,11), 36+81 == 117, triple(12,35,37), 144+1225 == 1369)   # (g)
print(F('2.5')**2 - F('1.5')**2 == 4, leg(2.5,1.5) == 2)         # (h)
