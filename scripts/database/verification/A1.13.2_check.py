#!/usr/bin/env python3
"""A1.13.2 Exponential Functions — recompute every example result and answer-key answer."""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x')


def ratios(pairs):
    xs = [F(p[0]) for p in pairs]
    dx = {xs[i + 1] - xs[i] for i in range(len(xs) - 1)}
    ys = [F(p[1]) for p in pairs]
    rs = {ys[i + 1] / ys[i] for i in range(len(ys) - 1)}
    return len(dx) == 1, (rs.pop() if len(rs) == 1 else None)


def diffs_const(pairs):
    ys = [F(p[1]) for p in pairs]
    return len({ys[i + 1] - ys[i] for i in range(len(ys) - 1)}) == 1


# Example A
print("ExA-i", 4 * 3 ** 5 == 972)
g8 = 2400 * 0.95 ** 8
print("ExA-ii", round(g8, 1) == 1592.2 and round(g8) == 1592 and round(0.95 ** 8, 4) == 0.6634)
# Example B
ok, r = ratios([(-1, 2.5), (0, 5), (1, 10), (2, 20)])
print("ExB-1", ok and r == 2 and all(F(5) * F(2) ** xx == yy for xx, yy in [(-1, F(5, 2)), (2, 20)]))
ok, r = ratios([(0, 1), (2, 5), (4, 9), (6, 13)])
print("ExB-2", ok and r is None and diffs_const([(0, 1), (2, 5), (4, 9), (6, 13)]))
print("ExB-2-ratios", [F(5, 1), F(9, 5), round(13 / 9, 2)] == [5, F(9, 5), 1.44] and F(9, 5) == F(18, 10))
# Example C
tab = {-2: F(2, 9), -1: F(2, 3), 0: 2, 1: 6, 2: 18}
print("ExC-table", all(2 * F(3) ** k == v for k, v in tab.items()))
print("ExC-left", [2 * F(3) ** k for k in (-1, -2, -3)] == [F(2, 3), F(2, 9), F(2, 27)])
# Example D
tab = {-2: -8, -1: -4, 0: -2, 1: -1, 2: F(-1, 2)}
print("ExD-table", all(-2 * F(1, 2) ** k == v for k, v in tab.items()))
# gold / mistakes
print("gold", 2 * 3 ** 4 == 162 and (2 * 3) ** 4 == 1296 and 5 * 3 ** 2 == 45 and 15 ** 2 == 225)
print("mist-neg", -2 * 0.5 ** 2 == -0.5)
print("mist-spacing", all(3 * 2 ** xx == yy for xx, yy in [(0, 3), (1, 6), (3, 24)]))

# Practice
print("(a)", 5 * 2 ** 6 == 320 and 5 * F(2) ** -2 == F(5, 4) == F(125, 100))
m4 = 900 * F(8, 10) ** 4
print("(b)", m4 == F(36864, 100) and round(float(m4), 1) == 368.6)
print("(b-chain)", [float(900 * F(8, 10) ** k) for k in (1, 2, 3)] == [720, 576, 460.8])
ok, r = ratios([(-1, 0.5), (0, 1.5), (1, 4.5), (2, 13.5)])
print("(c)", ok and r == 3 and all(F(3, 2) * F(3) ** xx == F(yy) for xx, yy in [(-1, 0.5), (0, 1.5), (1, 4.5), (2, 13.5)]))
ok, r = ratios([(0, 3), (1, 5), (2, 7), (3, 9)])
print("(d-i)", ok and r is None and diffs_const([(0, 3), (1, 5), (2, 7), (3, 9)]))
ok, r = ratios([(-2, 32), (0, 8), (2, 2), (4, 0.5)])
print("(d-ii)", ok and r == F(1, 4))
print("(e)", [6 * F(2) ** k for k in range(-2, 3)] == [F(3, 2), 3, 6, 12, 24])
print("(f)", [8 * F(1, 2) ** k for k in range(-1, 4)] == [16, 8, 4, 2, 1])
# (g) conceptual: rises iff (a>0 and b>1) or (a<0 and 0<b<1); checked against Holt-A1 §9-2 graph-shape box (p. 627)
def rises(a, b):
    return (a > 0 and b > 1) or (a < 0 and 0 < b < 1)
print("(g-i)", rises(0.5, 4) and 0.5 * 4 ** 0 == 0.5)
print("(g-ii)", not rises(7, 0.3) and 7 * 0.3 ** 0 == 7)
print("(g-iii)", not rises(-2, 5) and -2 * 5 ** 0 == -2 and -2 * 5 ** 1 == -10)
print("(h)", 25 * F(12, 10) ** 0 == 25 and 25 * F(12, 10) ** 3 == F(432, 10) and [float(25 * F(12, 10) ** k) for k in (1, 2)] == [30, 36])
print("(h-pct)", F(12, 10) - 1 == F(20, 100))
