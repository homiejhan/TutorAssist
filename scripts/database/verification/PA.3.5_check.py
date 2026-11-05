#!/usr/bin/env python3
"""PA.3.5 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F
from math import lcm

def M(w, n=0, d=1):
    return w + F(n, d)

def mixed(fr):
    w, r = divmod(fr.numerator, fr.denominator)
    return (w, r, fr.denominator)

# Example A: 2 3/4 + 1 5/6 = 4 7/12 ; LCD 12 ; 3 19/12 ; 55/12
s = M(2, 3, 4) + M(1, 5, 6)
print(lcm(4, 6) == 12 and s == M(4, 7, 12) and M(3, 19, 12) == s and F(11, 4) + F(11, 6) == F(55, 12) == s)
# Example B: 5 7/8 - 2 1/4 = 3 5/8
print(M(5, 7, 8) - M(2, 1, 4) == M(3, 5, 8) and M(3, 5, 8) + M(2, 2, 8) == M(5, 7, 8))
# Example C: 6 1/3 - 2 4/5 = 3 8/15 ; LCD 15 ; regroup 5 20/15 ; 95/15 - 42/15 = 53/15
d = M(6, 1, 3) - M(2, 4, 5)
print(lcm(3, 5) == 15 and F(5, 15) < F(12, 15) and M(5, 20, 15) == M(6, 5, 15) and d == M(3, 8, 15)
      and F(19, 3) - F(14, 5) == F(53, 15) == d and mixed(F(53, 15)) == (3, 8, 15))
# Example D: 4 - 1 3/7 = 2 4/7
print(4 - M(1, 3, 7) == M(2, 4, 7) and M(3, 7, 7) == 4)

# (a) 4 3/5
print(M(1, 2, 5) + M(3, 1, 5) == M(4, 3, 5))
# (b) 6 1/2
print(M(3, 5, 8) + M(2, 7, 8) == M(6, 1, 2) and F(12, 8) == M(1, 1, 2))
# (c) 7 1/6
print(M(4, 1, 2) + M(2, 2, 3) == M(7, 1, 6) and M(6, 7, 6) == M(7, 1, 6))
# (d) 4 2/3
print(M(7, 5, 6) - M(3, 1, 6) == M(4, 2, 3))
# (e) 2 1/2 ; regroup 4 5/4
print(M(5, 1, 4) - M(2, 3, 4) == M(2, 1, 2) and M(4, 5, 4) == M(5, 1, 4))
# (f) 4 7/18 ; LCD 18 ; 74/9 - 23/6 = 79/18
r = M(8, 2, 9) - M(3, 5, 6)
print(lcm(9, 6) == 18 and r == M(4, 7, 18) and M(7, 22, 18) == M(8, 4, 18) == M(8, 2, 9)
      and F(74, 9) == M(8, 2, 9) and F(23, 6) == M(3, 5, 6) and F(79, 18) == r)
# (g) 3 7/10
print(6 - M(2, 3, 10) == M(3, 7, 10) and M(5, 10, 10) == 6)
# (h) 8 1/4 - 3 5/8 = 4 5/8
print(M(8, 1, 4) - M(3, 5, 8) == M(4, 5, 8) and M(7, 10, 8) == M(8, 1, 4) and M(4, 5, 8) + M(3, 5, 8) == M(8, 1, 4))
# Watch-out claims: wrong flipped answer 4 7/15 != true value; 3 19/12 = 4 7/12
print(M(4, 7, 15) != M(6, 1, 3) - M(2, 4, 5) and M(3, 19, 12) == M(4, 7, 12))
