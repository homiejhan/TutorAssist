#!/usr/bin/env python3
"""A1.14.3 Multiplying and Dividing Rational Expressions — recompute every product/quotient from the
problem statement with sympy (cancel to lowest terms) and the numeric checks quoted in the lesson."""
import sympy as sp

x, y, a, b = sp.symbols('x y a b')


def same(expr, target):
    return sp.cancel(expr - target) == 0


R = sp.Rational
# Example A
e = (4 * x ** 2 / (9 * y)) * (3 * y ** 3 / (8 * x))
print("ExA", same(e, x * y ** 2 / 6) and e.subs({x: 1, y: 1}) == R(1, 6))
# Example B
e1 = (x ** 2 - 4) / (x ** 2 + 5 * x) * (3 * x / (x + 2))
e2 = (x ** 2 - 1) / (2 * x) * (6 * x ** 2 / (3 - 3 * x))
print("ExB-i", same(e1, 3 * (x - 2) / (x + 5)) and e1.subs(x, 1) == -R(1, 2))
print("ExB-ii", same(e2, -x * (x + 1)) and e2.subs(x, 2) == -6)
# Example C
e = (x ** 2 + 6 * x + 9) / (x ** 2 - 4) / ((x + 3) / (x - 2))
print("ExC", same(e, (x + 3) / (x + 2)) and e.subs(x, 0) == R(3, 2))
# Example D
e1 = (2 * x + 6) * x / (x ** 2 - 9)
e2 = (5 * x / (x + 1)) / (10 * x ** 2)
print("ExD-i", same(e1, 2 * x / (x - 3)) and e1.subs(x, 1) == -1)
print("ExD-ii", same(e2, 1 / (2 * x * (x + 1))) and e2.subs(x, 1) == R(1, 4))
# mistakes
print("mist", sp.cancel((x - 1) / (1 - x)) == -1 and sp.cancel(x / 3 * x / 5) == x ** 2 / 15)

# Practice
e = (3 * a ** 2 / (10 * b)) * (5 * b ** 2 / (9 * a))
print("(a)", same(e, a * b / 6) and e.subs({a: 1, b: 1}) == R(1, 6))
e = (x ** 2 - 9) / (4 * x) * (8 * x ** 2 / (x + 3))
print("(b)", same(e, 2 * x * (x - 3)) and e.subs(x, 1) == -4)
e = (x ** 2 + 7 * x + 10) / (x ** 2 - 1) * ((x - 1) / (x + 5))
print("(c)", same(e, (x + 2) / (x + 1)) and e.subs(x, 0) == 2)
e = (2 * x - 8) / x ** 2 * (x ** 3 / (16 - 4 * x))
print("(d)", same(e, -x / 2) and e.subs(x, 1) == -R(1, 2))
e = (x ** 2 - 4 * x) / (x + 3) / (x / (x ** 2 + 3 * x))
print("(e)", same(e, x * (x - 4)) and e.subs(x, 1) == -3)
e = (x ** 2 - 2 * x - 15) / (x ** 2 - 25) / ((x + 3) / (x ** 2 + 5 * x))
print("(f)", same(e, x) and e.subs(x, 1) == 1)
e = (6 * x ** 2 / (x ** 2 - 1)) / (3 * x)
print("(g)", same(e, 2 * x / (x ** 2 - 1)) and e.subs(x, 2) == R(4, 3))
area = (x ** 2 + 3 * x) / (x - 2)
length = (x + 3) / (x ** 2 - 4)
w = area / length
print("(h)", same(w, x * (x + 2)) and same(length * x * (x + 2), area) and sp.expand(x * (x + 2)) == x ** 2 + 2 * x)
