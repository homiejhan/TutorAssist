#!/usr/bin/env python3
"""A1.14.6 Solving Rational Equations — re-solve every equation from the problem statement with sympy,
screening extraneous roots against the original denominators."""
import sympy as sp

x, t = sp.symbols('x t')
R = sp.Rational


def solve_rational(lhs, rhs, var=x):
    """Clear denominators, solve, and keep only roots that satisfy the ORIGINAL equation."""
    num, den = sp.fraction(sp.together(lhs - rhs))
    roots = sp.solve(sp.Eq(num, 0), var)
    good = []
    for r in roots:
        try:
            if sp.simplify(lhs.subs(var, r) - rhs.subs(var, r)) == 0 and den.subs(var, r) != 0:
                good.append(r)
        except ZeroDivisionError:
            pass
    return sorted(roots, key=lambda z: float(z)), sorted(good, key=lambda z: float(z))


# Example A
print("ExA-i", solve_rational(x / 2 + (x - 1) / 3, sp.Integer(3)) == ([4], [4]))
print("ExA-ii", solve_rational(5 / x + R(1, 2), 7 / (2 * x)) == ([-3], [-3]) and (-R(10, 6) + R(3, 6)) == -R(7, 6))
# Example B
print("ExB", solve_rational(3 / x + x, sp.Integer(4)) == ([1, 3], [1, 3]))
# Example C
allr, good = solve_rational(x ** 2 / (x - 4), (3 * x + 4) / (x - 4))
print("ExC", allr == [-1, 4] and good == [-1] and (x ** 2 / (x - 4)).subs(x, -1) == -R(1, 5))
# Example D
allr, good = solve_rational(t / 6 + t / 9, sp.Integer(1), t)
print("ExD", good == [R(18, 5)] and float(R(18, 5)) == 3.6 and R(36, 60) == R(3, 5) and R(18, 5) / 6 + R(18, 5) / 9 == 1)
# mistakes
print("mist", R(1, 6) + R(1, 9) == R(5, 18) and 1 / (R(1, 6) + R(1, 9)) == R(18, 5))

# Practice
print("(a)", solve_rational(x / 5 + (x - 2) / 2, sp.Integer(6)) == ([10], [10]))
print("(b)", solve_rational(4 / x + R(3, 2), 11 / (2 * x)) == ([1], [1]))
print("(c)", solve_rational(2 / x + x, sp.Integer(3)) == ([1, 2], [1, 2]))
print("(d)", solve_rational(x / (x - 2), 2 / (x - 2) + 3) == ([2], []))
print("(e)", solve_rational(x ** 2 / (x + 3), 9 / (x + 3)) == ([-3, 3], [3]))
_, good = solve_rational(1 / (x - 1) + 2 / (x + 1), 5 / (x ** 2 - 1))
lcd_cleared = sp.solve(sp.Eq((x + 1) + 2 * (x - 1), 5), x)  # LCD (x-1)(x+1) times each term
print("(f)", good == [2] and lcd_cleared == [2] and sp.factor(x ** 2 - 1) == (x - 1) * (x + 1) and 1 + R(2, 3) == R(5, 3))
allr, good = solve_rational(t / 4 + t / 6, sp.Integer(1), t)
print("(g)", good == [R(12, 5)] and float(R(12, 5)) == 2.4 and R(24, 10) / 4 + R(24, 10) / 6 == 1 and R(2, 5) * 60 == 24)
allr, good = solve_rational(150 / (x + 10), 120 / x)
print("(h)", good == [40] and R(150, 50) == 3 and R(120, 40) == 3)
