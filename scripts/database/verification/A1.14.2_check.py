#!/usr/bin/env python3
"""A1.14.2 Simplifying Rational Expressions — recompute every simplification and every excluded value
from the problem statement with sympy."""
import sympy as sp

x, y, a, b = sp.symbols('x y a b')


def excl(den, var=x):
    return sorted(sp.solve(sp.Eq(den, 0), var))


def same(expr, target):
    return sp.simplify(sp.cancel(expr) - target) == 0 and sp.cancel(expr) == sp.cancel(target)


# Example A
print("ExA-1", excl(2 * x) == [0])
print("ExA-2", excl(3 * x - 12) == [4])
print("ExA-3", excl(x ** 2 - x - 6) == [-2, 3])
# Example B
print("ExB-1", sp.cancel(12 * x ** 3 * y / (18 * x * y ** 2)) == 2 * x ** 2 / (3 * y))
print("ExB-2", excl(x ** 2 + 3 * x) == [-3, 0] and same((4 * x + 12) / (x ** 2 + 3 * x), 4 / x) and ((4 * x + 12) / (x ** 2 + 3 * x)).subs(x, 1) == 4)
# Example C
e = (x ** 2 - 9) / (x ** 2 + x - 12)
print("ExC", excl(x ** 2 + x - 12) == [-4, 3] and same(e, (x + 3) / (x + 4)) and e.subs(x, 0) == sp.Rational(3, 4))
# Example D
e = (6 - 2 * x) / (x ** 2 - 9)
print("ExD", excl(x ** 2 - 9) == [-3, 3] and same(e, -2 / (x + 3)) and e.subs(x, 1) == -sp.Rational(1, 2))
# gold / mistakes
print("gold", ((x + 3) / (x + 5)).subs(x, 1) == sp.Rational(2, 3) and sp.cancel((x + 3) / (x + 5)) == (x + 3) / (x + 5))
print("key-ex", same((3 * x - 6) / (5 * x - 10), sp.Rational(3, 5)) and excl(5 * x - 10) == [2])

# Practice
print("(a-i)", excl(4 * x) == [0])
print("(a-ii)", excl(2 * x + 10) == [-5])
print("(a-iii)", excl(x ** 2 - 7 * x + 10) == [2, 5])
print("(b)", sp.cancel(20 * a ** 2 * b / (15 * a * b ** 3)) == 4 * a / (3 * b ** 2))
e = (5 * x - 15) / (x ** 2 - 3 * x)
print("(c)", excl(x ** 2 - 3 * x) == [0, 3] and same(e, 5 / x) and e.subs(x, 1) == 5)
e = (x ** 2 - 25) / (x ** 2 - 2 * x - 15)
print("(d)", excl(x ** 2 - 2 * x - 15) == [-3, 5] and same(e, (x + 5) / (x + 3)) and e.subs(x, 0) == sp.Rational(5, 3))
e = (2 * x ** 2 + 7 * x + 3) / (x ** 2 - 9)
print("(e)", excl(x ** 2 - 9) == [-3, 3] and sp.factor(2 * x ** 2 + 7 * x + 3) == (2 * x + 1) * (x + 3) and same(e, (2 * x + 1) / (x - 3)) and e.subs(x, 0) == -sp.Rational(1, 3))
e = (4 - x) / (x ** 2 - 16)
print("(f)", excl(x ** 2 - 16) == [-4, 4] and same(e, -1 / (x + 4)) and e.subs(x, 0) == -sp.Rational(1, 4))
e = (x ** 2 - 6 * x + 9) / (9 - x ** 2)
print("(g)", excl(9 - x ** 2) == [-3, 3] and same(e, -(x - 3) / (x + 3)) and same(e, (3 - x) / (x + 3)) and e.subs(x, 0) == 1)
e = (2 * x ** 2 + 9 * x + 4) / (x + 4)
print("(h)", sp.factor(2 * x ** 2 + 9 * x + 4) == (2 * x + 1) * (x + 4) and same(e, 2 * x + 1) and excl(x + 4) == [-4]
      and sp.expand((2 * x + 1) * (x + 4)) == 2 * x ** 2 + 9 * x + 4)
