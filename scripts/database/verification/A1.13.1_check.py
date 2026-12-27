#!/usr/bin/env python3
"""A1.13.1 Geometric Sequences — recompute every example result and answer-key answer."""
from fractions import Fraction as F


def ratio(seq):
    rs = {F(seq[i + 1]) / F(seq[i]) for i in range(len(seq) - 1)}
    return rs.pop() if len(rs) == 1 else None


def diff(seq):
    ds = {F(seq[i + 1]) - F(seq[i]) for i in range(len(seq) - 1)}
    return ds.pop() if len(ds) == 1 else None


def nth(a1, r, n):
    return F(a1) * F(r) ** (n - 1)


def extend(seq, k=3):
    r = ratio(seq)
    out, last = [], F(seq[-1])
    for _ in range(k):
        last *= r
        out.append(last)
    return out


# Example A
print("ExA-1", ratio([2, 10, 50, 250]) == 5 and extend([2, 10, 50, 250]) == [1250, 6250, 31250])
print("ExA-2", ratio([96, -48, 24, -12]) == F(-1, 2) and extend([96, -48, 24, -12]) == [6, -3, F(3, 2)])
# Example B
print("ExB-i", nth(3, 4, 6) == 3072)
print("ExB-ii", ratio([5, -15, 45, -135]) == -3 and nth(5, -3, 9) == 32805)
# Example C
print("ExC-r", ratio([12, 18, 27, F(81, 2)]) == F(3, 2))
print("ExC-arith7", 12 + 6 * 6 == 48 and diff([12, 18, 24, 30]) == 6)
print("ExC-geo7", nth(12, F(3, 2), 7) == F(136.6875))
print("ExC-pts", [float(nth(12, F(3, 2), n)) for n in range(1, 8)] == [12, 18, 27, 40.5, 60.75, 91.125, 136.6875])
print("ExC-n4", nth(12, F(3, 2), 4) == F(81, 2))
# Example D
print("ExD-r", ratio([24000, 19200, 15360]) == F(4, 5))
print("ExD-a6", nth(24000, F(4, 5), 6) == F(786432, 100))  # 7864.32
print("ExD-chain", [float(nth(24000, F(4, 5), n)) for n in (4, 5, 6)] == [12288, 9830.4, 7864.32])
# Gold box / mistakes
print("gold", 8 * (-2) ** 12 == 32768 and 8 * -(2 ** 12) == -32768)
print("mist-ratio", ratio([6, 18, 24, 38]) is None)

# Practice
print("(a)", ratio([3, 12, 48, 192]) == 4 and extend([3, 12, 48, 192]) == [768, 3072, 12288])
print("(b)", ratio([1250, 250, 50, 10]) == F(1, 5) and extend([1250, 250, 50, 10]) == [2, F(2, 5), F(2, 25)])
print("(c)", ratio([6, -18, 54, -162]) == -3 and extend([6, -18, 54, -162]) == [486, -1458, 4374])
print("(d)", nth(7, 2, 9) == 1792)
print("(e)", ratio([4096, 2048, 1024, 512]) == F(1, 2) and nth(4096, F(1, 2), 11) == 4)
print("(f-i)", ratio([2, 6, 18, 54]) == 3 and diff([2, 6, 18, 54]) is None)
print("(f-ii)", diff([2, 6, 10, 14]) == 4 and ratio([2, 6, 10, 14]) is None)
print("(f-iii)", diff([1, 4, 9, 16]) is None and ratio([1, 4, 9, 16]) is None)
print("(f-iii-vals)", [F(4) - 1, F(9) - 4, F(16) - 9] == [3, 5, 7] and [F(4, 1), F(9, 4), F(16, 9)] == [4, F(9, 4), F(16, 9)])
print("(f-iv)", ratio([81, -27, 9, -3]) == F(-1, 3))
print("(g)", ratio([5, 20, 80, 320]) == 4 and nth(5, 4, 7) == 20480 and nth(5, 4, 4) == 320)
print("(h)", ratio([250, 200, 160]) == F(4, 5) and nth(250, F(4, 5), 6) == F(8192, 100))
print("(h-chain)", [float(nth(250, F(4, 5), n)) for n in (4, 5, 6)] == [128, 102.4, 81.92])
