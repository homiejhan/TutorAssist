"""PA.2.1 Factors, Multiples, Divisibility — recompute every example and answer-key value from the problem."""


def factors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def pairs(n):
    return [(d, n // d) for d in range(1, n + 1) if n % d == 0 and d <= n // d]


def digit_sum(n):
    return sum(int(c) for c in str(n))


def rule(n, k):
    """the lesson's divisibility rule for k, applied to n"""
    if k == 2: return n % 10 in (0, 2, 4, 6, 8)
    if k == 3: return digit_sum(n) % 3 == 0
    if k == 4: return (n % 100) % 4 == 0
    if k == 5: return n % 10 in (0, 5)
    if k == 6: return rule(n, 2) and rule(n, 3)
    if k == 9: return digit_sum(n) % 9 == 0
    if k == 10: return n % 10 == 0


KS = [2, 3, 4, 5, 6, 9, 10]
# every rule agrees with true divisibility on 1..20000 (so the table is sound)
print(all(rule(n, k) == (n % k == 0) for n in range(1, 20001) for k in KS))

# ---- Vocabulary / Key idea
print(15 == 3 * 5 and divmod(36, 4) == (9, 0) and divmod(36, 5) == (7, 1))
print(pairs(36) == [(1, 36), (2, 18), (3, 12), (4, 9), (6, 6)] and factors(36) == [1, 2, 3, 4, 6, 9, 12, 18, 36])
print([rule(3516, k) for k in (2, 3, 4, 6)] == [True] * 4 and digit_sum(3516) == 15 and 16 == 4 * 4)
print(rule(3515, 5) and rule(3519, 9) and digit_sum(3519) == 18 and rule(3510, 10))
print(all((10 ** i - 1) % 9 == 0 for i in range(1, 7)))
# gold box
print(divmod(14, 4) == (3, 2) and 112 // 4 == 28 and 112 % 4 == 0 and 15 % 3 == 0 and 15 % 6 != 0)

# ---- Example A
print(factors(48) == [1, 2, 3, 4, 6, 8, 12, 16, 24, 48] and len(factors(48)) == 10)
print(pairs(48) == [(1, 48), (2, 24), (3, 16), (4, 12), (6, 8)] and divmod(48, 5) == (9, 3) and divmod(48, 7) == (6, 6))
# ---- Example B
print([9 * i for i in range(1, 7)] == [9, 18, 27, 36, 45, 54])
print(divmod(117, 9) == (13, 0) and digit_sum(117) == 9 and divmod(100, 9) == (11, 1))
print([m for m in range(50, 81) if m % 9 == 0] == [54, 63, 72])
# ---- Example C
print([k for k in KS if rule(3516, k)] == [2, 3, 4, 6] and [k for k in KS if 3516 % k == 0] == [2, 3, 4, 6])
print(3516 // 4 == 879 and 3516 // 6 == 586 and divmod(3516, 9) == (390, 6))
# ---- Example D
print([d for d in range(10) if (5200 + 10 * d + 4) % 9 == 0] == [7] and 5 + 2 + 4 == 11 and 5274 // 9 == 586)

# ---- Common mistakes
print(factors(23) == [1, 23] and len(factors(12)) == 6 and 13 % 3 != 0 and 14 % 4 != 0 and 16 % 6 != 0)

# ---- Practice
print(factors(60) == [1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30, 60] and divmod(60, 7) == (8, 4) and divmod(60, 8) == (7, 4))  # (a)
print(factors(49) == [1, 7, 49] and factors(23) == [1, 23])                                                          # (b)
print([12 * i for i in range(1, 6)] == [12, 24, 36, 48, 60] and divmod(150, 12) == (12, 6) and 12 * 12 == 144 and 12 * 13 == 156)  # (c)
print([k for k in KS if 8235 % k == 0] == [3, 5, 9] and [k for k in KS if rule(8235, k)] == [3, 5, 9] and digit_sum(8235) == 18 and 8235 // 9 == 915)  # (d)
print([k for k in KS if 41712 % k == 0] == [2, 3, 4, 6] and digit_sum(41712) == 15 and 41712 // 6 == 6952)        # (e)
L = [84, 90, 126, 215, 300]
print([digit_sum(n) for n in L] == [12, 9, 9, 8, 3] and [n for n in L if n % 6 == 0] == [84, 90, 126, 300] and [n for n in L if n % 9 == 0] == [90, 126])  # (f)
print([d for d in range(10) if (7302 + 10 * d) % 9 == 0] == [6] and 7362 % 6 == 0 and 7362 // 9 == 818 and 7362 // 6 == 1227)  # (g)
print(258 % 6 == 0 and 258 // 6 == 43 and divmod(258, 9) == (28, 6) and digit_sum(258) == 15)                      # (h)
