#!/usr/bin/env python3
"""PA.4.5 — recompute every example result and answer-key answer from the problem statement."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
getcontext().prec = 40

def long_div(n, d):
    """decimal expansion of n/d by long division -> (whole, non-repeating digits, repeating block)"""
    whole, r = divmod(n, d)
    digits, seen = [], {}
    while r and r not in seen:
        seen[r] = len(digits)
        r *= 10
        digits.append(r // d)
        r %= d
    if r == 0:
        return (whole, "".join(map(str, digits)), "")
    k = seen[r]
    return (whole, "".join(map(str, digits[:k])), "".join(map(str, digits[k:])))

def terminates(fr):
    d = fr.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1

# Vocabulary / key idea claims
print(long_div(3, 8) == (0, "375", "") and long_div(5, 11) == (0, "", "45") and long_div(7, 12) == (0, "58", "3")
      and F(3, 4) == F(75, 100) and 2 + F(3, 4) == F("2.75") and F(375, 1000) == F(3, 8) and F("2.08") == 2 + F(2, 25)
      and terminates(F(7, 8)) and terminates(F(11, 40)) and not terminates(F(5, 12)))
# Example A: 5/8 = 0.625 ; 625/1000 reduced by 125
print(long_div(5, 8) == (0, "625", "") and F(625, 1000) == F(5, 8) and 625 // 125 == 5 and 1000 // 125 == 8)
# Example B: 7/12 = 0.58(3) ; 0.5833*12 = 6.9996
print(long_div(7, 12) == (0, "58", "3") and D("0.5833") * 12 == D("6.9996"))
# Example C: 5/11 = 0.(45) ; 0.4545*11 = 4.9995
print(long_div(5, 11) == (0, "", "45") and D("0.4545") * 11 == D("4.9995"))
# Example D: 0.36 = 9/25 ; 3.125 = 3 1/8 = 25/8
print(F("0.36") == F(9, 25) == F(36, 100) and F("3.125") == 3 + F(1, 8) == F(25, 8) and F("0.125") == F(125, 1000) == F(1, 8))

# (a) 3/25 = 12/100 = 0.12 ; 7/20 = 35/100 = 0.35
print(long_div(3, 25) == (0, "12", "") and F(3, 25) == F(12, 100) and long_div(7, 20) == (0, "35", "") and F(7, 20) == F(35, 100))
# (b) 0.5625
print(long_div(9, 16) == (0, "5625", ""))
# (c) 0.(6) ; 0.8(3)
print(long_div(2, 3) == (0, "", "6") and long_div(5, 6) == (0, "8", "3"))
# (d) 3.(2)
print(long_div(29, 9) == (3, "", "2") and 3 + F(2, 9) == F(29, 9))
# (e) 9/20 ; 4/5
print(F("0.45") == F(9, 20) and F("0.8") == F(4, 5))
# (f) 0.875 = 875/1000 = 7/8 (GCF 125) ; 1/16
from math import gcd
print(F("0.875") == F(875, 1000) == F(7, 8) and gcd(875, 1000) == 125 and F("0.0625") == F(1, 16) == F(625, 10000) and gcd(625, 10000) == 625)
# (g) 4 7/20 = 87/20
print(F("4.35") == 4 + F(7, 20) == F(87, 20))
# (h) predictions and expansions
print(terminates(F(3, 16)) and not terminates(F(7, 15)) and terminates(F(9, 40))
      and 16 == 2 ** 4 and 15 == 3 * 5 and 40 == 2 ** 3 * 5
      and long_div(3, 16) == (0, "1875", "") and long_div(7, 15) == (0, "4", "6") and long_div(9, 40) == (0, "225", "")
      and F(9, 40) == F(225, 1000))
# (h) remainder chains quoted in the key
print([(30 // 16, 30 % 16), (140 // 16, 140 % 16), (120 // 16, 120 % 16), (80 // 16, 80 % 16)] == [(1, 14), (8, 12), (7, 8), (5, 0)]
      and [(70 // 15, 70 % 15), (100 // 15, 100 % 15)] == [(4, 10), (6, 10)])
# watch-out: 8/5 = 1.6 ; 1/3 repeats
print(F(8, 5) == F("1.6") and long_div(1, 3) == (0, "", "3"))
