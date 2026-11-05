#!/usr/bin/env python3
"""PA.3.4 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F
from math import lcm, gcd

def mixed(fr):
    w, r = divmod(fr.numerator, fr.denominator)
    return (w, r, fr.denominator)

# Example A: 5/12 + 11/12 = 16/12 = 4/3 = 1 1/3
s = F(5, 12) + F(11, 12)
print(s == F(16, 12) and gcd(16, 12) == 4 and s == F(4, 3) and mixed(s) == (1, 1, 3) and F(16, 12) - F(11, 12) == F(5, 12))
# Example B: 3/8 + 5/6 = 29/24 = 1 5/24 ; LCD 24 ; 9/24, 20/24 ; product form 58/48
s = F(3, 8) + F(5, 6)
print(lcm(8, 6) == 24 and F(3, 8) == F(9, 24) and F(5, 6) == F(20, 24) and s == F(29, 24)
      and mixed(s) == (1, 5, 24) and F(3 * 6 + 8 * 5, 8 * 6) == F(58, 48) == s)
# Example C: 7/10 - 4/15 = 13/30 ; LCD 30 ; 21/30, 8/30
d = F(7, 10) - F(4, 15)
print(lcm(10, 15) == 30 and F(7, 10) == F(21, 30) and F(4, 15) == F(8, 30) and d == F(13, 30)
      and d + F(4, 15) == F(7, 10))
# Example D: 2/3 + 1/4 = 11/12 ; 1 - 11/12 = 1/12
print(F(2, 3) + F(1, 4) == F(11, 12) and 1 - F(11, 12) == F(1, 12))

# (a) 7/9
print(F(2, 9) + F(5, 9) == F(7, 9))
# (b) 3/5
print(F(11, 15) - F(2, 15) == F(3, 5) and F(9, 15) == F(3, 5))
# (c) 11/12
print(F(1, 4) + F(2, 3) == F(11, 12))
# (d) 5/6 - 4/9 = 15/18 - 8/18 = 7/18
print(F(5, 6) - F(4, 9) == F(7, 18) and lcm(6, 9) == 18 and F(5, 6) == F(15, 18) and F(4, 9) == F(8, 18) and gcd(7, 18) == 1)
# (e) 5/12 + 3/4 = 14/12 = 7/6 = 1 1/6
print(F(5, 12) + F(3, 4) == F(14, 12) == F(7, 6) and F(3, 4) == F(9, 12) and mixed(F(7, 6)) == (1, 1, 6))
# (f) 1/2 + 1/6 + 2/9 = 8/9 ; LCD 18 ; 9+3+4 = 16
print(lcm(2, 6, 9) == 18 and F(1, 2) + F(1, 6) + F(2, 9) == F(16, 18) == F(8, 9))
# (g) 1 - 3/8 - 1/4 = 3/8 ; eaten 5/8
print(F(3, 8) + F(1, 4) == F(5, 8) and 1 - F(5, 8) == F(3, 8))
# (h) 3/4 + 2/3 = 17/12 = 1 5/12 < 1 1/2 ; spare 1/12
t = F(3, 4) + F(2, 3)
print(t == F(17, 12) and mixed(t) == (1, 5, 12) and t < F(3, 2) and F(3, 2) - t == F(1, 12))
# gold box: 1/2 + 1/3 != 2/5 and 2/5 < 1/2 ; watch-out: 3/8 + 5/6 != 8/14
print(F(1, 2) + F(1, 3) != F(2, 5) and F(2, 5) < F(1, 2) and F(3, 8) + F(5, 6) != F(8, 14))
