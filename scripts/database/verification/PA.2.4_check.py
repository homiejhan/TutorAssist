"""PA.2.4 Least Common Multiple — recompute every example and answer-key value from the problem."""
from math import gcd, lcm
from fractions import Fraction as F
from functools import reduce
from sympy import factorint


def lcm_list(a, b):
    """list multiples of the larger number until the smaller divides one"""
    big, small = max(a, b), min(a, b)
    m = big
    while m % small:
        m += big
    return m


def lcm_pf(*nums):
    fs = [factorint(n) for n in nums]
    primes = set().union(*fs)
    return reduce(lambda acc, p: acc * p ** max(f.get(p, 0) for f in fs), primes, 1)


def L(*nums):
    return reduce(lcm, nums)


# ---- Vocabulary / Key idea
print([12 * i for i in range(1, 5)] == [12, 24, 36, 48])
print(lcm_list(8, 12) == 24 and gcd(8, 12) * L(8, 12) == 8 * 12 == 96)
print(L(12, 18) == 36 and F(5, 12) == F(15, 36) and F(7, 18) == F(14, 36))
print(all(L(a, b) >= max(a, b) and L(a, b) <= a * b for a in range(1, 60) for b in range(1, 60)))

# ---- Example A
print(divmod(12, 8) == (1, 4) and divmod(24, 8) == (3, 0) and L(8, 12) == 24 and 24 // 12 == 2 and gcd(8, 12) == 4)
# ---- Example B
print(factorint(36) == {2: 2, 3: 2} and factorint(60) == {2: 2, 3: 1, 5: 1} and lcm_pf(36, 60) == 180 == L(36, 60))
print(180 // 36 == 5 and 180 // 60 == 3 and gcd(36, 60) == 12 and 12 * 180 == 36 * 60 == 2160)
# ---- Example C
print(L(6, 10, 15) == 30 == lcm_pf(6, 10, 15) and (30 // 6, 30 // 10, 30 // 15) == (5, 3, 2))
print(gcd(9, 14) == 1 and L(9, 14) == 126 == 9 * 14 and not any(m % 9 == 0 for m in range(14, 126, 14)))
# ---- Example D
print(factorint(12) == {2: 2, 3: 1} and factorint(18) == {2: 1, 3: 2} and L(12, 18) == 36 and (36 // 12, 36 // 18) == (3, 2))
print(sorted(set(range(12, 37, 12)) & set(range(18, 37, 18))) == [36])

# ---- Common mistakes
print(96 % 8 == 0 and 96 % 12 == 0 and 96 > 24 and 2 ** 2 * 3 == 12 == gcd(36, 60))

# ---- Practice
print(lcm_list(6, 9) == 18 == L(6, 9) and divmod(9, 6) == (1, 3) and gcd(6, 9) * 18 == 54 == 6 * 9)      # (a)
print(lcm_list(10, 25) == 50 == L(10, 25) and 25 % 10 != 0 and 50 // 10 == 5 and 50 // 25 == 2)          # (b)
print(factorint(24) == {2: 3, 3: 1} and lcm_pf(24, 36) == 72 == L(24, 36) and (72 // 24, 72 // 36) == (3, 2))  # (c)
print(gcd(14, 15) == 1 and L(14, 15) == 210 == 14 * 15 and 210 // 14 == 15)                                 # (d)
print(factorint(8) == {2: 3} and factorint(20) == {2: 2, 5: 1} and L(8, 12, 20) == 120 and (120 // 8, 120 // 12, 120 // 20) == (15, 10, 6))  # (e)
print(factorint(18) == {2: 1, 3: 2} and factorint(27) == {3: 3} and factorint(45) == {3: 2, 5: 1} and L(18, 27, 45) == 270
      and (270 // 18, 270 // 27, 270 // 45) == (15, 10, 6))                                                  # (f)
print(factorint(14) == {2: 1, 7: 1} and factorint(21) == {3: 1, 7: 1} and L(14, 21) == 42 and (42 // 14, 42 // 21) == (3, 2))  # (g)
print(F(9, 14) == F(27, 42) and F(5, 21) == F(10, 42) and 9 * 3 == 27 and 5 * 2 == 10)  # (g)
print(factorint(4) == {2: 2} and factorint(6) == {2: 1, 3: 1} and factorint(10) == {2: 1, 5: 1} and L(4, 6, 10) == 60)  # (h)
print((60 // 4, 60 // 6, 60 // 10) == (15, 10, 6) and not any(m % 4 == 0 and m % 6 == 0 for m in range(10, 60, 10)))
