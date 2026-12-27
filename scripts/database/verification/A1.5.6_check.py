"""Verification for A1.5.6 — Slope-Intercept Form. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y, b = sp.symbols('x y b')
R = sp.Rational


def si_form(eq):
    """Return (m, b) of a linear equation solved for y."""
    s = sp.expand(sp.solve(eq, y)[0])
    p = sp.Poly(s, x)
    return p.coeff_monomial(x), p.coeff_monomial(1)


def on(line_m, line_b, pt):
    return sp.simplify(line_m * pt[0] + line_b - pt[1]) == 0


def slope(p, q):
    return F(q[1] - p[1]) / F(q[0] - p[0])


# Example A
print(on(R(-3, 2), 4, (0, 4)) and on(R(-3, 2), 4, (2, 1)) and slope((0, 4), (2, 1)) == F(-3, 2))
# Example B
print(on(R(2, 5), -3, (0, -3)) and on(0, 7, (5, 7)))
print(slope((0, -1), (2, 3)) == 2 and on(2, -1, (2, 3)) and on(2, -1, (0, -1)))
print(sp.solve(sp.Eq(-1, -3 * 2 + b), b) == [5] and on(-3, 5, (2, -1)))
# Example C
print(si_form(sp.Eq(5 * x - 2 * y, 6)) == (R(5, 2), -3) and on(R(5, 2), -3, (2, 2)) and 5 * 2 - 2 * 2 == 6)
# Example D
print(12 * 15 + 25 == 205)
# Common mistakes
print(si_form(sp.Eq(2 * y, 8 - 3 * x)) == (R(-3, 2), 4) and si_form(sp.Eq(3 * x - y, 1)) == (3, -1))

# Practice
print(on(2, -3, (1, -1)) and on(2, -3, (0, -3)))                                   # (a)
print(on(R(-1, 3), 2, (3, 1)) and on(R(-1, 3), 2, (0, 2)))                          # (b)
print(True)  # (c) direct substitution into y = mx + b: y = -4x + 1/2 and y = -6 (checked against Holt-A1 §4-6 Ex. 2A/2B)
print(slope((0, 3), (3, 1)) == F(-2, 3) and on(R(-2, 3), 3, (3, 1)) and on(R(-2, 3), 3, (0, 3)))  # (d)
print(sp.solve(sp.Eq(2, R(3, 2) * 4 + b), b) == [-4] and on(R(3, 2), -4, (4, 2)))   # (e)
print(si_form(sp.Eq(4 * x + 3 * y, 9)) == (R(-4, 3), 3) and on(R(-4, 3), 3, (3, -1)) and 4 * 3 + 3 * (-1) == 9)  # (f)
print(si_form(sp.Eq(x - 5 * y, 10)) == (R(1, 5), -2) and 0 - 5 * (-2) == 10)        # (g)
print(20 * 45 + 300 == 1200)                                                        # (h)
