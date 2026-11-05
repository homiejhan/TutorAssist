#!/usr/bin/env python3
"""A1.14.5 Complex Fractions — recompute every simplification from the problem statement with sympy
plus the numeric spot checks quoted in the lesson."""
import sympy as sp

x, y, a, b, d = sp.symbols('x y a b d')
R = sp.Rational


def same(expr, target):
    return sp.cancel(sp.together(expr) - target) == 0


# Example A
e = (R(3, 4) + R(1, 2)) / R(5, 8)
print("ExA", e == 2 and R(3, 4) + R(1, 2) == R(5, 4) and R(5, 4) * R(8, 5) == 2 and (6 + 4) / 5 == 2)
# Example B
e = (1 + 2 / x) / (1 - 4 / x ** 2)
print("ExB", same(e, x / (x - 2)) and e.subs(x, 4) == 2 and sp.together(1 + 2 / x) == (x + 2) / x and sp.factor(sp.together(1 - 4 / x ** 2)) == (x - 2) * (x + 2) / x ** 2)
# Example B restrictions: original undefined exactly at x = 0, 2, -2
den_zero = set(sp.solve(x, x)) | set(sp.solve(sp.numer(sp.together(1 - 4 / x ** 2)), x))
print("ExB excl", den_zero == {0, 2, -2} and all(sp.nan == e.subs(x, v) or e.subs(x, v).has(sp.zoo) or not e.subs(x, v).is_finite for v in (0, 2, -2)))
# Example C
e = (2 / x - 1 / y) / (1 / (x * y) + 3 / x)
print("ExC", same(e, (2 * y - x) / (1 + 3 * y)) and e.subs({x: 1, y: 1}) == R(1, 4))
# Example D
e1 = (x - 4 / x) / (1 + 2 / x)
e2 = (x / (x + 1) - 1) / (1 + 2 / (x + 1))
print("ExD-i", same(e1, x - 2) and e1.subs(x, 4) == 2)
print("ExD-ii", same(e2, -1 / (x + 3)) and e2.subs(x, 1) == -R(1, 4))
# gold box (Blakely's example): LCD-cleared form
g = (2 - 11 / (2 * x - 1)) / (3 - 17 / (2 * x - 1))
print("gold", same(g, (2 * (2 * x - 1) - 11) / (3 * (2 * x - 1) - 17)))
# mistakes
print("mist", sp.simplify(a / (b / sp.Symbol('c')) - a * sp.Symbol('c') / b) == 0 and sp.simplify((a / b) / sp.Symbol('c') - a / (b * sp.Symbol('c'))) == 0)

# Practice
e = (R(2, 3) + R(1, 6)) / R(5, 9)
print("(a)", e == R(3, 2) and R(2, 3) + R(1, 6) == R(5, 6) and R(5, 6) * R(9, 5) == R(3, 2) and R(12 + 3, 10) == R(3, 2))
e = (1 / x + R(1, 2)) / R(1, 4)
print("(b)", same(e, 2 * (x + 2) / x) and e.subs(x, 2) == 4)
e = (3 / a - 1 / b) / (1 / (a * b))
print("(c)", same(e, 3 * b - a) and e.subs({a: 1, b: 1}) == 2)
e = (1 + 1 / x) / (1 - 1 / x ** 2)
print("(d)", same(e, x / (x - 1)) and e.subs(x, 2) == 2)
e = (x / 5 - 5 / x) / (R(1, 5) + 1 / x)
print("(e)", same(e, x - 5) and e.subs(x, 10) == 5)
e = (2 / (x + 3) + 1) / (1 - 4 / (x + 3))
print("(f)", same(e, (x + 5) / (x - 1)) and e.subs(x, 2) == 7)
e = (1 / x - 1 / y) / (x - y)
print("(g)", same(e, -1 / (x * y)) and e.subs({x: 1, y: 2}) == -R(1, 2))
e = 2 * d / (d / 12 + d / 18)
print("(h)", same(e, R(72, 5)) and float(R(72, 5)) == 14.4 and e.subs(d, 36) == R(72, 5) and 36 / 12 + 36 / 18 == 5)
