"""PA.2.3 Greatest Common Factor — recompute every example and answer-key value from the problem."""
from math import gcd
from functools import reduce
from sympy import factorint


def factors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def gcf_list(*nums):
    common = set(factors(nums[0]))
    for n in nums[1:]:
        common &= set(factors(n))
    return max(common)


def gcf_pf(*nums):
    """shared primes with smallest exponents, multiplied"""
    fs = [factorint(n) for n in nums]
    shared = set(fs[0]).intersection(*fs[1:])
    return reduce(lambda a, p: a * p ** min(f[p] for f in fs), shared, 1)


def G(*nums):
    return reduce(gcd, nums)


# ---- Vocabulary / Key idea
print(G(8, 15) == 1 and not any(len(factors(n)) == 2 for n in (8, 15)))
print(factorint(84) == {2: 2, 3: 1, 7: 1} and factorint(126) == {2: 1, 3: 2, 7: 1})
print(gcf_pf(84, 126) == 42 and 2 ** 2 * 3 ** 2 * 7 == 252 and 252 % 84 == 0 and 252 % 126 == 0)

# ---- Example A
print(factors(36) == [1, 2, 3, 4, 6, 9, 12, 18, 36] and factors(54) == [1, 2, 3, 6, 9, 18, 27, 54])
print(sorted(set(factors(36)) & set(factors(54))) == [1, 2, 3, 6, 9, 18] and G(36, 54) == 18 and G(36 // 18, 54 // 18) == 1)
# ---- Example B
print(G(84, 126) == 42 == gcf_pf(84, 126) and 84 // 42 == 2 and 126 // 42 == 3)
# ---- Example C
print(factorint(40) == {2: 3, 5: 1} and factorint(60) == {2: 2, 3: 1, 5: 1} and factorint(100) == {2: 2, 5: 2})
print(G(40, 60, 100) == 20 == gcf_pf(40, 60, 100) and G(2, 3, 5) == 1)
print(G(35, 48) == 1 and factorint(35) == {5: 1, 7: 1} and factorint(48) == {2: 4, 3: 1} and factors(35) == [1, 5, 7, 35])
# ---- Example D
print(G(48, 72) == 24 and factorint(48) == {2: 4, 3: 1} and factorint(72) == {2: 3, 3: 2} and 48 // 24 == 2 and 72 // 24 == 3 and G(2, 3) == 1)

# ---- Common mistakes
print(G(27, 64) == 1 and 252 > 126)

# ---- Practice
print(factors(24) == [1, 2, 3, 4, 6, 8, 12, 24] and factors(40) == [1, 2, 4, 5, 8, 10, 20, 40] and gcf_list(24, 40) == 8 == G(24, 40))  # (a)
print(factorint(45) == {3: 2, 5: 1} and factorint(72) == {2: 3, 3: 2} and G(45, 72) == 9 == gcf_pf(45, 72))                  # (b)
print(factorint(56) == {2: 3, 7: 1} and factorint(98) == {2: 1, 7: 2} and G(56, 98) == 14)                                   # (c)
print(factorint(27) == {3: 3} and factorint(64) == {2: 6} and G(27, 64) == 1)                                                # (d)
print(factorint(36) == {2: 2, 3: 2} and factorint(84) == {2: 2, 3: 1, 7: 1} and G(36, 60, 84) == 12 and (36 // 12, 60 // 12, 84 // 12) == (3, 5, 7))  # (e)
print(factorint(150) == {2: 1, 3: 1, 5: 2} and factorint(225) == {3: 2, 5: 2} and factorint(375) == {3: 1, 5: 3} and G(150, 225, 375) == 75)  # (f)
print(factorint(64) == {2: 6} and factorint(96) == {2: 5, 3: 1} and G(64, 96) == 32 and (64 // 32, 96 // 32) == (2, 3))      # (g)
print(factorint(180) == {2: 2, 3: 2, 5: 1} and factorint(300) == {2: 2, 3: 1, 5: 2} and G(180, 300) == 60)                   # (h)
print((180 // 60) * (300 // 60) == 15 and 15 * 60 ** 2 == 180 * 300 == 54000)
