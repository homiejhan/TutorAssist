#!/usr/bin/env python3
"""PA.15.1 Mean, Median, Mode, Range — recompute every example and answer from the data."""
from fractions import Fraction as F
from collections import Counter


def stats(data):
    d = sorted(F(str(x)) for x in data)
    n = len(d)
    mean = sum(d) / n
    median = d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2
    c = Counter(d)
    top = max(c.values())
    modes = sorted(k for k, v in c.items() if v == top) if top > 1 else []
    rng = d[-1] - d[0]
    return mean, median, modes, rng


def fr(s):
    return F(str(s))


# Example A
m, md, mo, r = stats([14, 9, 21, 14, 7, 30, 14, 11])
print("A", (m, md, mo, r) == (15, 14, [14], 23))
# Example B
m1, md1, mo1, r1 = stats([9, 10, 11, 12, 14, 16, 47])
m2, md2, mo2, r2 = stats([9, 10, 11, 12, 14, 16])
print("B with", (m1, md1, mo1, r1) == (17, 12, [], 38))
print("B without", (m2, md2, mo2, r2) == (12, fr("11.5"), [], 7))
print("B deltas", (m1 - m2, md1 - md2, r1 - r2) == (5, fr("0.5"), 31))
# Example C
m, md, mo, r = stats([9, 10, 9, 3, 9])
print("C", (m, md, mo) == (8, 9, [9]), stats([9, 9, 9, 10])[0] == fr("9.25"))
# Example D
print("D", 4 * 155 - (142 + 158 + 150) == 170, F(142 + 158 + 150 + 170, 4) == 155)

# Practice
print("(a)", stats([6, 11, 8, 6, 14, 9, 2]) == (8, 8, [6], 12))
print("(b)", stats([30, 25, 43, 20, 32, 25, 35, 30]) == (30, 30, [25, 30], 23))
print("(c)", stats([2.4, 3.1, 2.4, 4.6, 3.5]) == (fr("3.2"), fr("3.1"), [fr("2.4")], fr("2.2")))
w = stats([29, 36, 4, 33, 38, 34]); wo = stats([29, 36, 33, 38, 34])
print("(d) with", (w[0], w[1], w[3]) == (29, fr("33.5"), 34))
print("(d) without", (wo[0], wo[1], wo[3]) == (34, 34, 9))
print("(d) deltas", (wo[0] - w[0], wo[1] - w[1], w[3] - wo[3]) == (5, fr("0.5"), 25))
e = stats([180, 195, 210, 220, 900])
print("(e)", e[0] == 341 and e[1] == 210)
# (f) conceptual: (i) always — a mode occurs in the set (Holt ex. 38 "always"); (ii) sometimes (Holt ex. 36);
# (iii) never — greatest − least ≥ 0 by Holt's definition p. 702. Checked against Holt-A1 §10-3.
print("(f)", min(stats([6, 11, 8, 6, 14, 9, 2])[3], stats([2.4, 3.1, 2.4, 4.6, 3.5])[3]) >= 0)
print("(g)", 4 * 84 - (80 + 91 + 78) == 87, F(80 + 91 + 78 + 87, 4) == 84)
h = stats([42, 38, 45, 40, 38, 44, 96])
print("(h)", h == (49, 42, [38], 58))
