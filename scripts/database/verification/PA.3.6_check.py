#!/usr/bin/env python3
"""PA.3.6 — recompute every example result and answer-key answer from the problem statement."""
from fractions import Fraction as F

def M(w, n=0, d=1):
    return w + F(n, d)

# Key idea claims: 3/2 * 3/2 = 9/4 ; 3/4 * 20 = 15 ; 1 1/2 * 20 = 30
print(F(3, 2) * F(3, 2) == F(9, 4) and F(3, 4) * 20 == 15 and M(1, 1, 2) * 20 == 30)
# gold box: 2 1/2 * 3 = 7 1/2 (not 6 1/2)
print(M(2, 1, 2) * 3 == M(7, 1, 2) and M(2, 1, 2) * 3 != M(6, 1, 2))
# Example A: 3/4 * 2/5 = 6/20 = 3/10 < 3/4
print(F(3, 4) * F(2, 5) == F(6, 20) == F(3, 10) and F(3, 10) < F(3, 4))
# Example B: 2/3 of 45 = 30 ; 30/45 = 2/3 ; 45/3 = 15
print(F(2, 3) * 45 == 30 and F(30, 45) == F(2, 3) and 45 // 3 == 15)
# Example C: 2 1/2 * 1 3/5 = 4 ; distributive check
print(M(2, 1, 2) * M(1, 3, 5) == 4 and M(2, 1, 2) + F(5, 2) * F(3, 5) == 4 and F(5, 2) * F(3, 5) == M(1, 1, 2))
# Example D: 1 1/2 * 1 1/3 = 2 ; 1 1/3 + 2/3 = 2
print(M(1, 1, 2) * M(1, 1, 3) == 2 and M(1, 1, 3) + F(2, 3) == 2)

# (a) 10/21
print(F(2, 3) * F(5, 7) == F(10, 21))
# (b) 1/6 ; 20/120
print(F(5, 8) * F(4, 15) == F(1, 6) and F(20, 120) == F(1, 6))
# (c) 9/4 = 2 1/4
print(6 * F(3, 8) == F(9, 4) == M(2, 1, 4))
# (d) 24
print(F(3, 5) * 40 == 24)
# (e) 15/4 = 3 3/4
print(M(1, 2, 3) * M(2, 1, 4) == F(15, 4) == M(3, 3, 4))
# (f) 27/10 = 2 7/10
print(M(2, 2, 5) * M(1, 1, 8) == F(27, 10) == M(2, 7, 10))
# (g) 1/5 ; 36/180
print(F(3, 4) * F(2, 9) * F(6, 5) == F(1, 5) and F(36, 180) == F(1, 5))
# (h) 20 girls, 8 play ; 2/9 of 36 = 8
g = F(5, 9) * 36
print(g == 20 and F(2, 5) * g == 8 and F(5, 9) * F(2, 5) == F(2, 9) and F(2, 9) * 36 == 8)
# watch-out: 4 * 2/3 = 8/3 ; part-by-part wrong value 2 3/10 != 4
print(4 * F(2, 3) == F(8, 3) and M(2, 3, 10) != M(2, 1, 2) * M(1, 3, 5))
