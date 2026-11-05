#!/usr/bin/env python3
"""PA.3.3 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F
from math import lcm

def mixed(w, n, d):
    return w + F(n, d)

# Example A: 5/6 > 7/9, LCD 18, 15/18 vs 14/18, cross 45 vs 42
print(lcm(6, 9) == 18 and F(5, 6) == F(15, 18) and F(7, 9) == F(14, 18) and F(5, 6) > F(7, 9)
      and 5 * 9 == 45 and 6 * 7 == 42)
# Example B: order 3/8, 2/3, 7/16, 5/12 -> 3/8 < 5/12 < 7/16 < 2/3; LCD(8,16,12)=48; 18,21,20
print(sorted([F(3, 8), F(2, 3), F(7, 16), F(5, 12)]) == [F(3, 8), F(5, 12), F(7, 16), F(2, 3)]
      and lcm(8, 16, 12) == 48 and F(3, 8) == F(18, 48) and F(7, 16) == F(21, 48) and F(5, 12) == F(20, 48)
      and F(2, 3) > F(1, 2) and all(x < F(1, 2) for x in [F(3, 8), F(7, 16), F(5, 12)])
      and 5 * 16 == 80 and 12 * 7 == 84)
# Example C: 3 4/7 > 3 5/9; cross 36 vs 35; LCD 63
print(mixed(3, 4, 7) > mixed(3, 5, 9) and 4 * 9 == 36 and 7 * 5 == 35 and lcm(7, 9) == 63
      and F(4, 7) == F(36, 63) and F(5, 9) == F(35, 63))

# (a) 4/9 < 5/9 ; 3/5 > 3/8
print(F(4, 9) < F(5, 9) and F(3, 5) > F(3, 8))
# (b) LCD 24: 14/24 < 15/24
print(lcm(12, 8) == 24 and F(7, 12) == F(14, 24) and F(5, 8) == F(15, 24) and F(7, 12) < F(5, 8))
# (c) 9/15 = 6/10 = 3/5; cross products 90 = 90
print(F(9, 15) == F(6, 10) == F(3, 5) and 9 * 10 == 15 * 6 == 90)
# (d) > 1/2: 5/9 and 11/20 only; 4/8 equals 1/2
print([x for x in [F(5, 9), F(7, 15), F(11, 20), F(4, 8)] if x > F(1, 2)] == [F(5, 9), F(11, 20)]
      and F(4, 8) == F(1, 2))
# (e) 8/13 < 5/8 ; cross 64 vs 65
print(8 * 8 == 64 and 13 * 5 == 65 and F(8, 13) < F(5, 8))
# (f) 2/3 < 3/4 < 5/6 < 7/8 ; LCD 24 ; 20,18,21,16
print(sorted([F(5, 6), F(3, 4), F(7, 8), F(2, 3)]) == [F(2, 3), F(3, 4), F(5, 6), F(7, 8)]
      and lcm(6, 4, 8, 3) == 24 and [F(5, 6), F(3, 4), F(7, 8), F(2, 3)] == [F(20, 24), F(18, 24), F(21, 24), F(16, 24)])
# (g) 2 3/4 < 2 7/9 < 2 5/6 < 3 1/8 ; LCD(6,4,9)=36 ; 30, 27, 28
L = [mixed(2, 5, 6), mixed(2, 3, 4), mixed(3, 1, 8), mixed(2, 7, 9)]
print(sorted(L) == [mixed(2, 3, 4), mixed(2, 7, 9), mixed(2, 5, 6), mixed(3, 1, 8)]
      and lcm(6, 4, 9) == 36 and F(5, 6) == F(30, 36) and F(3, 4) == F(27, 36) and F(7, 9) == F(28, 36))
# (h) 13/16 < 7/8 = 14/16 ; short by 1/16
print(F(13, 16) < F(7, 8) and F(7, 8) == F(14, 16) and F(7, 8) - F(13, 16) == F(1, 16))
# gold box: 5/8 > 5/11 ; watch-out: 7/16 < 2/3 ; 2 7/8 < 3 1/8 ; 5/6 = 15/18
print(F(5, 8) > F(5, 11) and F(7, 16) < F(2, 3) and mixed(2, 7, 8) < mixed(3, 1, 8) and F(5, 6) == F(15, 18))
