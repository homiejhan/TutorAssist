#!/usr/bin/env python3
"""PA.15.3 Box-and-whisker plots — recompute five-number summaries (Holt/TI convention: odd count leaves the
median out of both halves), IQRs, ranges and MADs from the raw data."""
from fractions import Fraction as F


def median(d):
    d = sorted(d); n = len(d)
    return F(d[n // 2]) if n % 2 else F(d[n // 2 - 1] + d[n // 2], 2)


def five(d):
    d = sorted(d); n = len(d)
    lo = d[: n // 2]
    hi = d[(n + 1) // 2:]
    return (F(d[0]), median(lo), median(d), median(hi), F(d[-1]))


def mad(d):
    m = F(sum(d), len(d))
    return m, F(sum(abs(F(x) - m) for x in d), len(d))


A = [14, 9, 20, 6, 16, 12, 25, 9, 13, 16, 8, 11]
fA = five(A)
print("A five", fA == (6, 9, F(25, 2), 16, 25), "IQR", fA[3] - fA[1] == 7, "range", fA[4] - fA[0] == 19)
sA = sorted(A)
print("A quarters", sA[:3] == [6, 8, 9], sA[-3:] == [16, 20, 25], all(9 <= x <= 16 for x in sA[3:9]))
B = [14, 11, 16, 12, 10, 13, 11, 14, 12]
fB = five(B)
print("B five", fB == (10, 11, 12, 14, 16), "IQR", fB[3] - fB[1] == 3, "range", fB[4] - fB[0] == 6)
ana, ben = (20, 30, 40, 50, 75), (15, 35, 45, 50, 60)   # figure values
print("C", ben[2] > ana[2], ana[3] - ana[1] == 20, ben[3] - ben[1] == 15, ana[4] - ana[0] == 55,
      ben[4] - ben[0] == 45, ana[4] - ben[4] == 15)
mD, madD = mad([4, 7, 8, 9, 12])
print("D", mD == 8, madD == 2, sum(F(x) - 8 for x in [4, 7, 8, 9, 12]) == 0)

a = five([18, 26, 15, 22, 30, 18, 20, 26])
print("(a)", a == (15, 18, 21, 26, 30), a[3] - a[1] == 8)
b = five([7, 3, 9, 12, 5, 8, 10, 4, 6, 15, 8])
print("(b)", b == (3, 5, 8, 10, 15))
c = (12, 20, 26, 34, 48)  # figure values
print("(c)", c[3] - c[1] == 14, c[4] - c[0] == 36, F(1, 4) * 40 == 10)
c1, c2 = (55, 70, 80, 88, 96), (62, 72, 78, 84, 100)  # figure values
print("(d)", c1[2] > c2[2], c2[3] - c2[1] == 12, c1[3] - c1[1] == 18, max(c1[4], c2[4]) == c2[4] == 100)
mE, madE = mad([10, 13, 15, 18, 19])
print("(e)", mE == 15, madE == F(14, 5) == F("2.8"))
mP, madP = mad([6, 8, 10, 12, 14]); mQ, madQ = mad([9, 10, 10, 10, 11])
print("(f)", mP == mQ == 10, madP == F("2.4"), madQ == F("0.4"), madP / madQ == 6)
# (g) conceptual: five-number summary has no mean (Holt p. 704); box = Q1..Q3 = middle half (IQR "range of the
# middle half", Holt p. 704); each quartile holds one-fourth of the values (Holt p. 704). Checked against those lines.
print("(g)", True)
dA, dB = (18, 24, 30, 36, 60), (20, 27, 31, 34, 40)
print("(h)", dB[3] - dB[1] == 7, dB[4] - dB[0] == 20, dA[3] - dA[1] == 12, dA[4] - dA[0] == 42, min(dA[0], dB[0]) == 18)
