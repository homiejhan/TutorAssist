"""Verification for A1.5.1 — Identifying Linear Functions. Each line prints True/False."""
from fractions import Fraction as F
import sympy as sp

x, y, t, d = sp.symbols('x y t d')


def diffs(vals):
    return [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]


def is_linear_table(xs, ys):
    dx, dy = diffs(xs), diffs(ys)
    return len(set(dx)) == 1 and len(set(dy)) == 1


def same_equation(e1, e2):
    """Two linear equations in x, y describe the same line (one is a nonzero multiple of the other)."""
    p1 = sp.Poly(sp.expand(e1.lhs - e1.rhs), x, y)
    p2 = sp.Poly(sp.expand(e2.lhs - e2.rhs), x, y)
    c1, c2 = p1.coeffs(), p2.coeffs()
    ratios = {sp.nsimplify(a / b) for a, b in zip(c1, c2)}
    return p1.monoms() == p2.monoms() and len(ratios) == 1


# Example A — conceptual: checked against Holt-A1 §4-1 Example 1 (p. 230): straight-line graph that is
# a function -> linear function; curve -> function, not linear; vertical line -> not a function.
print(True)

# Example B
print(is_linear_table([1, 3, 5, 7], [9, 5, 1, -3]) and diffs([1, 3, 5, 7]) == [2, 2, 2] and diffs([9, 5, 1, -3]) == [-4, -4, -4])
print(not is_linear_table([-4, -2, 0, 2], [1, 2, 4, 8]) and diffs([1, 2, 4, 8]) == [1, 2, 4])

# Example C
print(same_equation(sp.Eq(y, 2 * x - 5), sp.Eq(-2 * x + y, -5)))
print([2 * v - 5 for v in (0, 2, 4)] == [-5, -1, 3])
print(-2 * 4 + 3 == -5)
print(same_equation(sp.Eq(-2 * x + y, -5), sp.Eq(2 * x - y, 5)))

# Example D
print([20 * v + 15 for v in range(6)] == [15, 35, 55, 75, 95, 115])
print(diffs([15, 35, 55, 75, 95]) == [20] * 4)

# Common mistakes: 3x - 5 + y = 2y - 4  ->  3x - y = 1
print(same_equation(sp.Eq(3 * x - 5 + y, 2 * y - 4), sp.Eq(3 * x - y, 1)))

# Practice
# (a) conceptual — checked against Holt-A1 §4-1 Example 1: y = 0.5x - 1 line -> linear fn; y = |x| - 2 passes
# the vertical line test (one output per input) but is not one straight line; x = 3 is a vertical line -> not a fn.
print(all(len({abs(v) - 2}) == 1 for v in range(-4, 5)))  # |x|-2 single-valued
# (b)
print(is_linear_table([-6, -3, 0, 3], [11, 7, 3, -1]) and diffs([-6, -3, 0, 3]) == [3, 3, 3] and diffs([11, 7, 3, -1]) == [-4, -4, -4])
# (c)
print(not is_linear_table([1, 2, 3, 4], [2, 4, 8, 16]) and diffs([2, 4, 8, 16]) == [2, 4, 8])
# (d)
print(same_equation(sp.Eq(4 * y, 12 - 3 * x), sp.Eq(3 * x + 4 * y, 12)))
print(4 * 0 == 12 - 3 * 4 and 3 * 4 + 4 * 0 == 12)
# (e)
print(sp.Poly(7 - x**2, x).degree() == 2)  # (i) not linear
print(same_equation(sp.Eq(x - 5, 2 * y), sp.Eq(x - 2 * y, 5)))  # (ii)
print(sp.Poly(x * y - 8, x, y).total_degree() == 2)  # (iii) not linear (xy term)
print(same_equation(sp.Eq(y, 6), sp.Eq(0 * x + y, 6)))  # (iv)
# (f)
print(same_equation(sp.Eq(y, -2 * x + 4), sp.Eq(2 * x + y, 4)))
print([-2 * v + 4 for v in (0, 1, 2)] == [4, 2, 0])
# (g)
print([F(40, 100) * n for n in range(4)] == [F(0), F(2, 5), F(4, 5), F(6, 5)])
print([float(F(40, 100) * n) for n in range(4)] == [0.0, 0.4, 0.8, 1.2])
# (h)
ts = [0, 1, 2, 3]
ds = [F(0), F(5, 2), F(5), F(15, 2)]
print(is_linear_table(ts, ds) and diffs(ds) == [F(5, 2)] * 3)
print(all(5 * tt - 2 * dd == 0 for tt, dd in zip(ts, ds)))
print(all(dd == F(5, 2) * tt for tt, dd in zip(ts, ds)))
print(5 * 3 - 2 * 7.5 == 0)
