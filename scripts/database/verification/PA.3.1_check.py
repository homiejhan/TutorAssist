#!/usr/bin/env python3
"""PA.3.1 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F
from math import gcd

def lowest(n, d):
    g = gcd(n, d)
    return (n // g, d // g)

# Example A: 3-foot ribbon in 4 equal pieces -> each piece 3/4 ft; 4 pieces make 3 ft
print(F(3, 4) == F(3) / 4 and 4 * F(3, 4) == 3)
# Example B: 5/8 with denominator 40 -> 25/40
print(F(25, 40) == F(5, 8) and 40 // 8 == 5 and 5 * 5 == 25)
# Example C: 48/72 -> 2/3, GCF 24
print(gcd(48, 72) == 24 and lowest(48, 72) == (2, 3))
# Example D: 35/36 already lowest, GCF 1
print(gcd(35, 36) == 1)

# (a) 3/8 eaten, 5/8 left (both lowest)
print(lowest(3, 8) == (3, 8) and lowest(8 - 3, 8) == (5, 8))
# (b) 9/12 -> 3/4, GCF 3
print(gcd(9, 12) == 3 and lowest(9, 12) == (3, 4))
# (c) 2/5 = 4/10 = 10/25 = 14/35
print(F(4, 10) == F(2, 5) and F(10, 25) == F(2, 5) and F(14, 35) == F(2, 5))
# (d) 7/9 = 49/63
print(F(49, 63) == F(7, 9))
# (e) 60/84 -> 5/7, GCF 12 = 2*2*3
print(gcd(60, 84) == 12 == 2 * 2 * 3 and 60 == 2 * 2 * 3 * 5 and 84 == 2 * 2 * 3 * 7 and lowest(60, 84) == (5, 7))
# Watch-out box: 36/60 -> 18/30 -> 3/5 with GCF 12
print(F(36, 60) == F(18, 30) == F(3, 5) and gcd(36, 60) == 12)
# (f) 105/135 -> 7/9, GCF 15
print(gcd(105, 135) == 15 and lowest(105, 135) == (7, 9))
# (g) 13/18 lowest; 12/18 -> 2/3 (GCF 6); 14/18 -> 7/9 (GCF 2)
print(gcd(13, 18) == 1 and gcd(12, 18) == 6 and lowest(12, 18) == (2, 3)
      and gcd(14, 18) == 2 and lowest(14, 18) == (7, 9))
# (h) 20/32 -> 5/8 (GCF 4); 12/32 -> 3/8; sum 1
print(gcd(20, 32) == 4 and lowest(20, 32) == (5, 8) and lowest(32 - 20, 32) == (3, 8)
      and F(5, 8) + F(3, 8) == 1)
# Watch-out box claims: 18/30 shares 6; 16/64 = 1/4; 13/32 != 1/2
print(gcd(18, 30) == 6 and F(16, 64) == F(1, 4) and F(13, 32) != F(1, 2))
