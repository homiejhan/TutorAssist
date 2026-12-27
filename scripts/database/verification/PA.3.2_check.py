#!/usr/bin/env python3
"""PA.3.2 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F

def mixed(fr):
    """improper fraction -> (whole, numerator, denominator) with the fraction part in lowest terms"""
    w, r = divmod(fr.numerator, fr.denominator)
    part = F(r, fr.denominator)
    return (w, part.numerator, part.denominator)

def improper(w, n, d):
    return F(w * d + n, d)

# Example A: 3 5/8 -> 29/8
print(improper(3, 5, 8) == F(29, 8) and divmod(29, 8) == (3, 5))
# Example B: 47/6 -> 7 5/6
print(mixed(F(47, 6)) == (7, 5, 6) and 7 * 6 + 5 == 47)
# Example C: 7/4 = 1 3/4 (between 1 and 2); 2 1/4 = 9/4; 9 - 7 = 2 steps = half a unit
print(mixed(F(7, 4)) == (1, 3, 4) and improper(2, 1, 4) == F(9, 4) and F(9, 4) - F(7, 4) == F(1, 2))
# figure positions: P at 1.75 = 7/4, Q at 2.25 = 9/4
print(F(7, 4) == F("1.75") and F(9, 4) == F("2.25"))
# Example D: 36/9 = 4; 50/8 = 6 1/4; 25/4 = 50/8
print(F(36, 9) == 4 and mixed(F(50, 8)) == (6, 1, 4) and F(25, 4) == F(50, 8))

# (a) 5/5 improper (=1), 9/4 improper, 3/7 proper, 2 1/2 mixed
print(F(5, 5) == 1 and 9 >= 4 and 3 < 7)
# (b) 2 3/5 = 13/5 ; 5 3/4 = 23/4
print(improper(2, 3, 5) == F(13, 5) and improper(5, 3, 4) == F(23, 4) and 5 * 4 + 3 == 23)
# (c) 4 7/10 = 47/10 ; 10 2/3 = 32/3
print(improper(4, 7, 10) == F(47, 10) and improper(10, 2, 3) == F(32, 3))
# (d) 19/3 = 6 1/3 ; 23/7 = 3 2/7
print(mixed(F(19, 3)) == (6, 1, 3) and mixed(F(23, 7)) == (3, 2, 7))
# (e) 34/6 = 5 R 4 = 5 4/6 = 5 2/3 ; check 17/3 = 34/6
print(divmod(34, 6) == (5, 4) and mixed(F(34, 6)) == (5, 2, 3) and F(4, 6) == F(2, 3) and 5 * 3 + 2 == 17 and F(17, 3) == F(34, 6))
# (f) 5 = 30/6 ; 56/8 = 7 R 0
print(F(30, 6) == 5 and divmod(56, 8) == (7, 0) and F(56, 8) == 7)
# (g) 13/4 = 3 1/4 -> R at 3.25; P at 2.25 = 2 1/4; Q at 2.75 = 2 3/4
print(divmod(13, 4) == (3, 1) and mixed(F(13, 4)) == (3, 1, 4) and F(13, 4) == F("3.25")
      and mixed(F("2.25")) == (2, 1, 4) and mixed(F("2.75")) == (2, 3, 4))
# (h) 2 2/3 cups / (1/3 cup) = 8 scoops
print(improper(2, 2, 3) / F(1, 3) == 8 and 8 * F(1, 3) == improper(2, 2, 3))
# Watch-out claims: 3 9/4 = 5 1/4 ; 6 2/8 = 6 1/4
print(improper(3, 9, 4) == improper(5, 1, 4) and F(2, 8) == F(1, 4))
