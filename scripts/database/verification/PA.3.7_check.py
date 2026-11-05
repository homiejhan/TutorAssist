#!/usr/bin/env python3
"""PA.3.7 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F

def M(w, n=0, d=1):
    return w + F(n, d)

def mixed(fr):
    w, r = divmod(fr.numerator, fr.denominator)
    return (w, r, fr.denominator)

# vocabulary / key idea claims: 3/4 * 4/3 = 1 ; 2 1/4 / (1/16) = 36 ; gold: 6 / (3/4) = 8 > 6
print(F(3, 4) * F(4, 3) == 1 and M(2, 1, 4) / F(1, 16) == 36 and M(2, 1, 4) * 16 == 36 and 6 / F(3, 4) == 8 > 6)
# Example A: 3/4 / 2/5 = 15/8 = 1 7/8 ; check 15/8 * 2/5 = 3/4
q = F(3, 4) / F(2, 5)
print(q == F(15, 8) and mixed(q) == (1, 7, 8) and q * F(2, 5) == F(3, 4))
# Example B: 5/6 / 10 = 1/12 ; 6 / 3/4 = 8
print(F(5, 6) / 10 == F(5, 60) == F(1, 12) and 6 / F(3, 4) == 8 and F(1, 12) * 10 == F(5, 6) and 8 * F(3, 4) == 6)
# Example C: 3 1/2 / 1 3/4 = 2
print(M(3, 1, 2) / M(1, 3, 4) == 2 and 2 * M(1, 3, 4) == M(3, 1, 2))
# Example D: 5 1/4 / 3/4 = 7
print(M(5, 1, 4) / F(3, 4) == 7 and 7 * F(3, 4) == M(5, 1, 4))

# (a) reciprocals 9/4, 1/7, 3/7, 8
print(F(4, 9) * F(9, 4) == 1 and 7 * F(1, 7) == 1 and M(2, 1, 3) * F(3, 7) == 1 and F(1, 8) * 8 == 1)
# (b) 5/6
print(F(2, 3) / F(4, 5) == F(10, 12) == F(5, 6))
# (c) 3/2 = 1 1/2
print(F(7, 8) / F(7, 12) == F(12, 8) == F(3, 2) == M(1, 1, 2))
# (d) 3/10
print(F(9, 10) / 3 == F(9, 30) == F(3, 10))
# (e) 20
print(8 / F(2, 5) == 20)
# (f) 12/5 = 2 2/5
print(M(2, 2, 3) / M(1, 1, 9) == F(72, 30) == F(12, 5) == M(2, 2, 5))
# (g) 12
print(M(4, 1, 2) / F(3, 8) == F(72, 6) == 12)
# (h) 16 2/3 -> 16 bags, 1/4 lb left
q = M(6, 1, 4) / F(3, 8)
print(q == F(50, 3) and mixed(q) == (16, 2, 3) and F(2, 3) * F(3, 8) == F(1, 4)
      and M(6, 1, 4) - 16 * F(3, 8) == F(1, 4))
# watch-out: flipping dividend gives 8/15 != 15/8
print(F(4, 3) * F(2, 5) == F(8, 15) != F(3, 4) / F(2, 5))
