"""Verification for A1.5.2 — Using Intercepts. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y = sp.symbols('x y')


def intercepts(eq):
    """x- and y-intercepts of a linear equation sp.Eq in x, y (None if no such intercept)."""
    xi = sp.solve(eq.subs(y, 0), x)
    yi = sp.solve(eq.subs(x, 0), y)
    return (xi[0] if xi else None, yi[0] if yi else None)


# Example A — graph y = (2/3)x + 2 ; table y = 3 - x
print(intercepts(sp.Eq(y, sp.Rational(2, 3) * x + 2)) == (-3, 2))
tab = {-2: 5, 0: 3, 2: 1, 4: -1}
print(all(3 - k == v for k, v in tab.items()) and intercepts(sp.Eq(y, 3 - x)) == (3, 3))
# Example B
print(intercepts(sp.Eq(5 * x - 2 * y, 20)) == (4, -10))
print(5 * 4 - 2 * 0 == 20 and 5 * 0 - 2 * (-10) == 20)
# Example C
e = sp.Eq(y, 3 - sp.Rational(3, 4) * x)
print(sp.simplify((3 * x + 4 * y - 12) - 4 * (y - (3 - sp.Rational(3, 4) * x))) == 0)  # same equation
print(intercepts(e) == (4, 3))
print(e.subs({x: 8, y: -3}) == True and 3 * 8 + 4 * (-3) == 12)
# Example D
print([800 - 50 * t for t in (0, 4, 8, 12, 16)] == [800, 600, 400, 200, 0])
print(intercepts(sp.Eq(y, 800 - 50 * x)) == (16, 800) and 50 * 16 == 800)
# Common mistakes
print(intercepts(sp.Eq(y, 3))[0] is None and intercepts(sp.Eq(x, -2))[1] is None)
print(intercepts(sp.Eq(y, 2 * x)) == (0, 0))

# Practice
print(intercepts(sp.Eq(y, 2 * x + 4)) == (-2, 4))                      # (a)
tb = {-1: 8, 0: 6, 1: 4, 2: 2, 3: 0}
print(all(6 - 2 * k == v for k, v in tb.items()) and tb[0] == 6 and [k for k, v in tb.items() if v == 0] == [3])  # (b)
print(intercepts(sp.Eq(4 * x + 3 * y, 24)) == (6, 8))                  # (c)
print(intercepts(sp.Eq(-2 * y, 5 * x - 10)) == (2, 5))                  # (d)
print(sp.simplify((5 * x + 2 * y - 10) - (-(-2 * y - (5 * x - 10)))) == 0)  # (d) standard form equivalent
print(-2 * 5 == 5 * 0 - 10)
print(intercepts(sp.Eq(3 * y - 9, 6 * x)) == (sp.Rational(-3, 2), 3))   # (e)
print(sp.Eq(3 * y - 9, 6 * x).subs({x: 1, y: 5}) == True)
print(sp.solve(sp.Eq(3 * y - 9, 6 * x), y)[0] == 2 * x + 3)             # (e) key graph y = 2x + 3
print(intercepts(sp.Eq(y, 2 - sp.Rational(2, 5) * x)) == (5, 2))        # (f)
print(sp.simplify((2 * x + 5 * y - 10) - 5 * (y - (2 - sp.Rational(2, 5) * x))) == 0)
print(2 - sp.Rational(2, 5) * 10 == -2 and 2 * 10 + 5 * (-2) == 10)
print(intercepts(sp.Eq(y, 1200 - 150 * x)) == (8, 1200) and 150 * 8 == 1200)  # (g)
print(intercepts(sp.Eq(8 * x + 12 * y, 240)) == (30, 20))               # (h)
print(8 * 30 == 240 and 12 * 20 == 240)
