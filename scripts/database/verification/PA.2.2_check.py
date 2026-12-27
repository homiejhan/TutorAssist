"""PA.2.2 Prime Factorization — recompute every example and answer-key value from the problem."""
from sympy import factorint, isprime, primerange
from math import prod


def ladder(n):
    """repeated division by the smallest prime that goes in; returns the divisor list"""
    out, p = [], 2
    while n > 1:
        if n % p == 0:
            out.append(p)
            n //= p
        else:
            p += 1
    return out


def classify(n):
    if n < 2: return "neither"
    return "prime" if isprime(n) else "composite"


# ---- Vocabulary / Key idea
print(isprime(7) and factorint(6) == {2: 1, 3: 1} and classify(1) == "neither")
print(factorint(180) == {2: 2, 3: 2, 5: 1} and list(primerange(1, 50)) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47])
# "a composite number always has a prime factor p with p*p <= n" — checked for n up to 10000
print(all(min(factorint(n)) ** 2 <= n for n in range(4, 10001) if not isprime(n)))
# gold box
print(isprime(2) and [p for p in primerange(1, 1000) if p % 2 == 0] == [2])

# ---- Example A
print(classify(51) == "composite" and 51 == 3 * 17 and classify(53) == "prime" and divmod(53, 7) == (7, 4) and 11 ** 2 > 53)
print(classify(1) == "neither" and classify(91) == "composite" and 91 == 7 * 13)
# ---- Example B
print(factorint(180) == {2: 2, 3: 2, 5: 1} and 180 == 10 * 18 == 12 * 15 and 4 * 9 * 5 == 180)
# ---- Example C
print(ladder(1260) == [2, 2, 3, 3, 5, 7] and factorint(1260) == {2: 2, 3: 2, 5: 1, 7: 1})
print([1260 // 2, 630 // 2, 315 // 3, 105 // 3, 35 // 5] == [630, 315, 105, 35, 7] and 36 * 5 * 7 == 1260)
# ---- Example D
print(ladder(3920) == [2, 2, 2, 2, 5, 7, 7] and factorint(3920) == {2: 4, 5: 1, 7: 2})
print(3920 % 14 == 0 and 3920 // 14 == 280 and 2 ** 3 * 5 * 7 == 280 and divmod(3920, 12) == (326, 8) and 16 * 5 * 49 == 3920)

# ---- Common mistakes
print(57 == 3 * 19 and 2 * 9 * 10 == 180 and 11 ** 2 > 53 and 7 ** 2 <= 91)

# ---- Practice
print([classify(n) for n in (1, 2, 39, 47, 57, 61)] == ["neither", "prime", "composite", "prime", "composite", "prime"])  # (a)
print(39 == 3 * 13 and divmod(47, 7) == (6, 5) and 57 == 3 * 19 and divmod(61, 7) == (8, 5))
print(factorint(72) == {2: 3, 3: 2} and 72 == 8 * 9)                                   # (b)
print(factorint(450) == {2: 1, 3: 2, 5: 2} and ladder(450) == [2, 3, 3, 5, 5])          # (c)
print(factorint(196) == {2: 2, 7: 2} and ladder(196) == [2, 2, 7, 7])                   # (d)
print(factorint(1575) == {3: 2, 5: 2, 7: 1} and ladder(1575) == [3, 3, 5, 5, 7])        # (e)
print(factorint(2376) == {2: 3, 3: 3, 11: 1} and ladder(2376) == [2, 2, 2, 3, 3, 3, 11]) # (f)
print(2 ** 3 * 5 * 11 == 440 and 440 % 10 == 0 and 440 // 10 == 44)                    # (g)
# (h) brute force: smallest n with 3 distinct primes; smallest n with exactly 3 prime factors (with multiplicity), not all distinct
three_distinct = min(n for n in range(2, 1000) if len(factorint(n)) == 3 and sum(factorint(n).values()) == 3)
three_not_distinct = min(n for n in range(2, 1000) if sum(factorint(n).values()) == 3 and len(factorint(n)) < 3)
print(three_distinct == 30 and three_not_distinct == 8)
