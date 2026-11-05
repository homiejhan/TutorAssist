#!/usr/bin/env python3
"""A1.13.3 Exponential Growth and Decay — recompute every example result and answer-key answer
from the problem statements (Holt-A1 §9-3 formulas: y=a(1±r)^t, A=P(1+r/n)^(nt), A=P(0.5)^t)."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F


def cents(v):
    return D(repr(v)).quantize(D("0.01"), rounding=ROUND_HALF_UP)


def growth(a, r, t):
    return a * (1 + r) ** t


def decay(a, r, t):
    return a * (1 - r) ** t


def compound(P, r, n, t):
    return P * (1 + r / n) ** (n * t)


def halflife(P, elapsed, hl):
    return P * 0.5 ** (elapsed / hl)


# Example A
v = growth(850, 0.06, 12)
print("ExA", cents(v) == D("1710.37") and round(1.06 ** 12, 4) == 2.0122 and round(1.06 ** 12, 2) == 2.01)
# Example B
v = compound(2500, 0.04, 4, 3)
print("ExB", cents(v) == D("2817.06") and round(1.01 ** 12, 5) == 1.12683 and F(2500) * F(112, 100) == 2800)
# Example C
v = decay(9200, 0.025, 6)
print("ExC", round(v) == 7903 and round(v, 1) == 7903.4 and round(0.975 ** 6, 5) == 0.85907 and 9200 * 0.85 == 7820)
# Example D
print("ExD", halflife(60, 32, 8) == 3.75 and halflife(60, 40, 8) == 1.875 and 32 / 8 == 4 and 40 / 8 == 5)
# gold box / mistakes
print("gold", 1000 * F(6, 10) ** 3 == 216 and 1000 * F(4, 10) ** 3 == 64)
print("mist-h", abs(750 * 0.7 ** 2 - 367.5) < 1e-9 and abs(750 * 0.3 ** 2 - 67.5) < 1e-9)
print("mist-key", F(1) + F(7, 100) == F(107, 100) and 1 - F(85, 100) == F(15, 100))

# Practice
v = growth(600, 0.05, 10)
print("(a)", cents(v) == D("977.34") and round(1.05 ** 10, 5) == 1.62889)
v = growth(4200, 0.02, 15)
print("(b)", round(v) == 5653 and round(v, 1) == 5652.6 and round(1.02 ** 15, 5) == 1.34587)
v = compound(3000, 0.024, 12, 5)
print("(c)", cents(v) == D("3382.09") and abs(0.024 / 12 - 0.002) < 1e-12 and round(1.002 ** 60, 5) == 1.12736)
v = compound(9500, 0.05, 1, 8)
print("(d)", cents(v) == D("14035.83") and round(1.05 ** 8, 5) == 1.47746)
v = decay(21000, 0.14, 7)
print("(e)", cents(v) == D("7306.48") and round(0.86 ** 7, 5) == 0.34793)
print("(f)", halflife(96, 20, 4) == 3 and 20 / 4 == 5 and 0.5 ** 5 == 0.03125)
# (g) growth iff base > 1; rate = |base - 1|  (checked against Holt-A1 §9-3, p. 637 "value inside the parentheses")
print("(g-i)", 1.08 > 1 and abs(1.08 - 1 - 0.08) < 1e-12)
print("(g-ii)", 0.955 < 1 and abs(1 - 0.955 - 0.045) < 1e-12)
print("(g-iii)", F(3, 4) < 1 and 1 - F(3, 4) == F(25, 100))
print("(g-iv)", 1.5 > 1 and 1.5 - 1 == 0.5)
print("(h)", 750 * F(7, 10) ** 2 == F(36750, 100) and 750 * F(3, 10) ** 2 == F(6750, 100) and F(7, 10) ** 2 == F(49, 100))
