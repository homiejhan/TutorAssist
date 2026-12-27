"""PA.1.4 Powers and Exponents — recompute every example and answer-key value from the problem."""
from functools import reduce


def power(b, n):
    return reduce(lambda p, _: p * b, range(n), 1)


def running(b, n):
    out, p = [], 1
    for _ in range(n):
        p *= b
        out.append(p)
    return out


def as_power(num, base):
    """exponent n with base**n == num, found by listing powers (Jacobs' method)"""
    n, p = 0, 1
    while p < num:
        p *= base
        n += 1
    return n if p == num else None


# ---- Key idea
print(3 * 4 == 4 + 4 + 4 == 12 and power(4, 3) == 4 * 4 * 4 == 64)
print(running(3, 4) == [3, 9, 27, 81] and power(6, 1) == 6)
print(power(10, 4) == 10000 and str(power(10, 4)) == "1" + "0" * 4)
print(running(5, 4) == [5, 25, 125, 625] and as_power(625, 5) == 4)
print(power(4, 5) == 1024 and power(4, 6) == 4 * 1024 == 4096)
# gold box
print(power(2, 3) == 8 and 2 * 3 == 6 and power(5, 2) == 25 and power(2, 5) == 32)

# ---- Example A
print(7 * 7 * 7 * 7 * 7 == power(7, 5))
print(10 * 10 * 10 * 10 == 10000 and running(10, 4) == [10, 100, 1000, 10000])

# ---- Example B
print(running(2, 6) == [2, 4, 8, 16, 32, 64] and power(2, 6) == 64)
print(running(5, 3) == [5, 25, 125] and power(12, 2) == 144 and power(1, 12) == 1)
print(2 * power(2, 5) == 64 and 5 * power(5, 2) == 125)

# ---- Example C
print(as_power(256, 2) == 8 and as_power(256, 4) == 4 and as_power(256, 16) == 2)
print(running(2, 8) == [2, 4, 8, 16, 32, 64, 128, 256] and running(4, 4) == [4, 16, 64, 256])

# ---- Example D
print(9 * 9 == power(9, 2) == 81 and 4 * 4 * 4 == power(4, 3) == 64 and 4 * power(4, 2) == 64)

# ---- Common mistakes
print(power(5, 4) == 625 and 5 * 4 == 20 and power(3, 4) == 81 and 3 * 4 == 12)
print(power(2, 10) == 1024 and power(10, 6) == 1000000 and power(1, 100) == 1)

# ---- Practice
# (a)
print(6 * 6 * 6 * 6 == power(6, 4) and 10 ** 7 == 10 * 10 * 10 * 10 * 10 * 10 * 10)
# (b)
print(running(4, 3) == [4, 16, 64] and power(4, 3) == 64 and power(9, 2) == 81)
# (c) conceptual: base 12, exponent 5 — checked against Blakely-ACA §1.3 p. 17 (base / exponent)
#     and Jacobs-EA Ch. 1 L. 5 p. 29 ("2 raised to the second power").
print(True)
# (d)
print(running(2, 7) == [2, 4, 8, 16, 32, 64, 128] and running(5, 4) == [5, 25, 125, 625])
print(power(1, 20) == 1 and power(11, 2) == 121)
# (e)
print(power(10, 5) == 100000 and power(10, 8) == 100000000)
# (f)
print(as_power(216, 6) == 3 and running(6, 3) == [6, 36, 216])
print(as_power(512, 8) == 3 and running(8, 3) == [8, 64, 512])
print(as_power(512, 2) == 9 and running(2, 9) == [2, 4, 8, 16, 32, 64, 128, 256, 512])
# (g)
print(power(7, 4) == 2401 and 7 * 2401 == power(7, 5) == 16807)
# (h)
print(power(4, 6) == 4096 and running(4, 6) == [4, 16, 64, 256, 1024, 4096] and 4 * power(4, 5) == 4096)
