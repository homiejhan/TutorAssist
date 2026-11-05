# GE.2.1 check: patterns, counterexamples and the collinearity traps.
from fractions import Fraction as Fr
from sympy import isprime, sqrt, N
# Example A
print([sum(range(1, 2*n, 2)) for n in range(1, 6)] == [1, 4, 9, 16, 25] and sum(range(1, 20, 2)) == 100)
# Example B
vals = [n*n + n + 11 for n in range(11)]
print(vals == [11, 13, 17, 23, 31, 41, 53, 67, 83, 101, 121] and all(isprime(v) for v in vals[:10]) and not isprime(121))
# Example C
s = N(sqrt(73) + sqrt(29), 8); t = N(sqrt(194), 8)
print(abs(s - 13.929) < 0.0005 and abs(t - 13.928) < 0.0005 and s > t)
print(Fr(5, 13) * 8 == Fr(40, 13) and abs(float(Fr(40, 13)) - 3.08) < 0.005 and Fr(3, 8) != Fr(2, 5))
# Example D: rhombus side 4 angle 60 is not a square
print(60 != 90)
# Practice
seq = [4*n - 1 for n in range(1, 7)]
print(seq == [3, 7, 11, 15, 19, 23] and 4*20 - 1 == 79)                     # (a)
print([2*n for n in (1, 2, 3)] == [2, 4, 6] and 2*10 == 20)                 # (b)
print(all(a*(a + 1) % 2 == 0 for a in range(-50, 50)) and (-3)*(-2) == 6)   # (c)
print(Fr(1, 2)**2 < Fr(1, 2) and not 0**2 > 0 and not 1**2 > 1)           # (d)
print(90 + 90 == 180 and not 90 > 90)                                       # (e)
print(isprime(2) and 2 % 2 == 0 and not isprime(15))                        # (f)
print(Fr(5, 12) * 5 == Fr(25, 12) and Fr(25, 12) != 2 and abs(float(Fr(25, 12)) - 2.08) < 0.005)   # (g)
hs = lambda n: n*(n - 1)//2
print([hs(n) for n in (2, 3, 4, 5, 6)] == [1, 3, 6, 10, 15] and hs(10) == 45)                     # (h)
