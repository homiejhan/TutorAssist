#!/usr/bin/env python3
"""A1.14.1 Inverse Variation — recompute every example result and answer-key answer from the data
(Jacobs-EA Ch. 2 L. 6 / Holt glossary: inverse variation y = k/x, i.e. xy = k constant; direct: y/x constant)."""
from fractions import Fraction as F
import sympy as sp

x, y = sp.symbols('x y')


def products(xs, ys):
    return [F(a) * F(b) for a, b in zip(xs, ys)]


def ratios(xs, ys):
    return [F(b) / F(a) for a, b in zip(xs, ys)]


def kind(xs, ys):
    p, r = products(xs, ys), ratios(xs, ys)
    if len(set(p)) == 1:
        return "inverse", p[0]
    if len(set(r)) == 1:
        return "direct", r[0]
    return "neither", None


# Example A
print("ExA-1", kind([1, 2, 4, 8], [24, 12, 6, 3]) == ("inverse", 24))
print("ExA-2", kind([1, 2, 3, 4], [10, 9, 8, 7]) == ("neither", None) and products([1, 2, 3, 4], [10, 9, 8, 7]) == [10, 18, 24, 28]
      and all(11 - a == b for a, b in zip([1, 2, 3, 4], [10, 9, 8, 7])))
print("ExA-3", kind([2, 4, 6], [5, 10, 15]) == ("direct", F(5, 2)) and products([2, 4, 6], [5, 10, 15]) == [10, 40, 90])
# Example B: solve each for y and test the form k/x
def is_inverse(eq):
    sol = sp.solve(eq, y)[0]
    k = sp.simplify(sol * x)
    return (k.is_constant() and k != 0), k
print("ExB-1", is_inverse(sp.Eq(x * y, 12)) == (True, 12))
print("ExB-2", is_inverse(sp.Eq(y, x / 5))[0] is False and sp.simplify(sp.solve(sp.Eq(y, x / 5), y)[0] / x) == sp.Rational(1, 5))
print("ExB-3", is_inverse(sp.Eq(3 * y, 8 / x)) == (True, sp.Rational(8, 3)) and 3 * F(4, 3) == F(8, 2) and 2 * F(4, 3) == F(8, 3))
print("ExB-4", is_inverse(sp.Eq(y, 4 / x + 1))[0] is False)
# Example C
k = 4 * 9
print("ExC", k == 36 and F(36, 6) == 6 and sp.solve(sp.Eq(4 * 9, 6 * y), y)[0] == 6)
# Example D
print("ExD", [F(180, s) for s in (30, 45, 60, 90)] == [6, 4, 3, 2] and all(s * F(180, s) == 180 for s in (30, 45, 60, 90)))

# Practice
print("(a-1)", kind([1, 2, 3, 6], [18, 9, 6, 3]) == ("inverse", 18))
print("(a-2)", kind([1, 2, 3, 4], [12, 10, 8, 6]) == ("neither", None) and products([1, 2, 3, 4], [12, 10, 8, 6]) == [12, 20, 24, 24]
      and ratios([1, 2, 3, 4], [12, 10, 8, 6]) == [12, 5, F(8, 3), F(3, 2)])
print("(a-3)", kind([2, 5, 10], [4, 10, 20]) == ("direct", 2))
print("(b-i)", is_inverse(sp.Eq(x * y, -20)) == (True, -20))
print("(b-ii)", sp.simplify(sp.solve(sp.Eq(y, 7 * x), y)[0] / x) == 7 and is_inverse(sp.Eq(y, 7 * x))[0] is False)
print("(b-iii)", is_inverse(sp.Eq(y, 3 / x - 2))[0] is False and sp.simplify(sp.solve(sp.Eq(y, 3 / x - 2), y)[0] / x).is_constant() is False)
print("(b-iv)", is_inverse(sp.Eq(2 * y, 9 / x)) == (True, sp.Rational(9, 2)) and F(9, 2) == F(45, 10))
print("(c)", 2 * 15 == 30 and F(30, 10) == 3)
print("(d)", 9 * 4 == 36 and sp.solve(sp.Eq(24 * x, 36), x)[0] == sp.Rational(3, 2) and F(36, 24) == F(15, 10))
print("(e)", 3 * 20 == 60 and F(60, 6) == 10 and F(60, 5) == 12 and F(60, 15) == 4 and products([3, 6, 12, 15], [20, 10, 5, 4]) == [60] * 4)
print("(f)", [F(12, a) for a in (1, 2, 3, 4, 6, 12)] == [12, 6, 4, 3, 2, 1])
print("(g)", 8 * 15 == 120 and F(120, 12) == 10)
# (h) conceptual: checked against Jacobs-EA Ch. 2 L. 6 Set III ex. 13 (sugar/price, swim time/rate vary inversely)
print("(h)", kind([1, 2, 3], [F(5), F(10), F(15)])[0] == "direct" and kind([4, 8, 12], [F(1, 4), F(1, 8), F(1, 12)])[0] == "inverse")
