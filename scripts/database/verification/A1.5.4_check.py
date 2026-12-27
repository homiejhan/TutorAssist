"""Verification for A1.5.4 — The Slope Formula. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y = sp.symbols('x y')


def m(p, q):
    run = q[0] - p[0]
    return None if run == 0 else F(q[1] - p[1]) / F(run)


def intercept_pts(eq):
    xi = sp.solve(eq.subs(y, 0), x)[0]
    yi = sp.solve(eq.subs(x, 0), y)[0]
    return (xi, 0), (0, yi)


# Example A
print(m((3, -5), (-2, 1)) == F(-6, 5) and m((-2, 1), (3, -5)) == F(-6, 5))
# Example B
print(m((-3, 1), (3, 5)) == F(2, 3))
print(all((sp.Rational(2, 3) * x + 3).subs(x, a) == b for a, b in [(-3, 1), (3, 5)]))  # graph passes through
tab = [(1, 11), (3, 5), (5, -1), (7, -7)]
print(m(tab[0], tab[1]) == -3 and m(tab[2], tab[3]) == -3 and all(11 - 3 * (a - 1) == b for a, b in tab))
# Example C
print(m((2, 42), (6, 18)) == -6 and all((54 - 6 * x).subs(x, a) == b for a, b in [(2, 42), (6, 18)]))
print(42 - 4 * 6 == 18)
# Example D
e = sp.Eq(4 * x - 3 * y, 24)
p, q = intercept_pts(e)
print(p == (6, 0) and q == (0, -8) and m(p, q) == F(4, 3))
print(e.subs({x: 3, y: -4}) == True and m((6, 0), (3, -4)) == F(4, 3))

# Practice
print(m((2, 7), (5, 1)) == -2 and m((5, 1), (2, 7)) == -2)         # (a)
print(m((-4, -3), (2, 6)) == F(3, 2))                                # (b)
print(m((-6, 2), (5, 2)) == 0 and m((3, 8), (3, -1)) is None)        # (c)
td = [(0, 30), (4, 50), (8, 70), (12, 90)]
print(m(td[0], td[1]) == 5 and m(td[2], td[3]) == 5)                 # (d)
print(m((-2, 4), (4, -5)) == F(-3, 2) and all((-sp.Rational(3, 2) * x + 1).subs(x, a) == b for a, b in [(-2, 4), (4, -5)]))  # (e)
p, q = intercept_pts(sp.Eq(3 * x + 5 * y, 30))
print(p == (10, 0) and q == (0, 6) and m(p, q) == F(-3, 5))          # (f)
print(3 * 5 + 5 * 3 == 30 and m((5, 3), (10, 0)) == F(-3, 5))
p, q = intercept_pts(sp.Eq(7 * y, 2 * x - 28))
print(p == (14, 0) and q == (0, -4) and m(p, q) == F(2, 7))          # (g)
print(m((1, 2400), (F(7, 2), 3150)) == 300 and 2400 + F(5, 2) * 300 == 3150)  # (h)
