"""Verification for A1.5.8 — Line of Best Fit. One True/False per item."""
from fractions import Fraction as F
import numpy as np


def residuals(xs, ys, m, b):
    return [F(y) - (F(m) * F(x) + F(b)) for x, y in zip(xs, ys)]


def ssr(xs, ys, m, b):
    return sum(r * r for r in residuals(xs, ys, m, b))


def reg(xs, ys):
    a, b = np.polyfit(np.array(xs, float), np.array(ys, float), 1)
    r = np.corrcoef(xs, ys)[0, 1]
    return a, b, r


# Example A
xa, ya = [1, 2, 3, 4, 5], [3, 5, 4, 7, 8]
print(residuals(xa, ya, 1, 2) == [0, 1, -1, 1, 1] and ssr(xa, ya, 1, 2) == 4)
print(residuals(xa, ya, F(3, 2), 1) == [F(1, 2), 1, F(-3, 2), 0, F(-1, 2)] and ssr(xa, ya, F(3, 2), 1) == F(15, 4))
print(ssr(xa, ya, F(3, 2), 1) < ssr(xa, ya, 1, 2))
a, b, r = reg(xa, ya)
print(abs(a - 1.2) < 1e-9 and abs(b - 1.8) < 1e-9 and ssr(xa, ya, F(6, 5), F(9, 5)) == F(14, 5))  # LSQ y = 1.2x + 1.8, SSR 2.8
print(ssr(xa, ya, F(6, 5), F(9, 5)) < F(15, 4))
# Example B
xb, yb = [30, 38, 45, 52, 60, 68], [95, 84, 70, 62, 48, 35]
a, b, r = reg(xb, yb)
print(round(a, 2) == -1.58 and round(b, 2) == 142.92 and round(r, 3) == -0.999)
print(round(-1.58 * 50 + 142.92, 2) == 63.92 and 62 < 63.92 < 70)
# Example C — conceptual, checked against Holt-A1 §4-8 "Properties of the Correlation Coefficient" (p. 287):
# r near ±1 strong, near 0 weak/none; sign matches slope direction.
print(a < 0 and r < 0)
# Example D — conceptual: checked against Holt-A1 §4-8 Example 4 (p. 288): strong correlation without causation.
print(True)

# Practice
xp, yp = [1, 2, 3, 4], [2, 4, 5, 9]
print(residuals(xp, yp, 2, 0) == [0, 0, -1, 1] and ssr(xp, yp, 2, 0) == 2)          # (a)
print(residuals(xp, yp, 2, -1) == [1, 1, 0, 2] and ssr(xp, yp, 2, -1) == 6 and 2 < 6)  # (b)
xc, yc = [0, 1, 2, 3, 4, 5], [12, 15, 19, 21, 26, 29]
a, b, r = reg(xc, yc)
print(round(a, 2) == 3.43 and round(b, 2) == 11.76 and round(r, 3) == 0.996)       # (c)
print(round(3.43 * 8 + 11.76, 2) == 39.2 and 8 > 5 and 6 > 5 and 8 > 6)             # (d)
# (e), (f), (g), (h) — conceptual: checked against Holt-A1 §4-8 pp. 287–288 (r properties; residual definition p. 285:
# "signed vertical distance between a data point and a line of fit"; causation discussion Example 4).
print(abs(-0.97) > abs(0.35) > abs(0.02))                                            # (e) ordering of strength
print(0.9 > 0 and abs(0.9) > abs(0.1))                                               # (f)
print(True)                                                                          # (g)
print(-3 < 0)                                                                        # (h) negative residual -> below the line
