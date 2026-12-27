#!/usr/bin/env python3
"""A1.14.4 Adding and Subtracting Rational Expressions — recompute every sum/difference and LCD from the
problem statement with sympy, plus the numeric spot checks quoted in the lesson."""
import sympy as sp

x, y, a, b = sp.symbols('x y a b')
R = sp.Rational


def same(expr, target):
    return sp.cancel(expr - target) == 0


def lcd(*dens):
    return sp.factor(sp.lcm([sp.factor(d) for d in dens]))


# Example A
e1 = 3 * x / (x + 4) + 12 / (x + 4)
e2 = (x ** 2 + 5) / (x - 2) - (4 * x + 1) / (x - 2)
print("ExA-i", same(e1, 3) and e1.subs(x, 1) == 3)
print("ExA-ii", same(e2, x - 2) and e2.subs(x, 3) == 1 and sp.expand(x ** 2 + 5 - (4 * x + 1)) == x ** 2 - 4 * x + 4)
# Example B
print("ExB-1", sp.expand(lcd(6 * x ** 2 * y, 9 * x * y ** 3)) == 18 * x ** 2 * y ** 3)
print("ExB-2", sp.expand(lcd(x ** 2 - 9, x ** 2 + 6 * x + 9)) == sp.expand((x - 3) * (x + 3) ** 2))
print("ExB-3", sp.expand(lcd(x, x - 3)) == sp.expand(x * (x - 3)))
print("ExB-chk", sp.cancel(18 * x ** 2 * y ** 3 / (9 * x * y ** 3)) == 2 * x and sp.cancel((x - 3) * (x + 3) ** 2 / (x ** 2 - 9)) == x + 3)
# Example C
e1 = 5 / (2 * x) + 3 / x ** 2
e2 = 2 / (x - 3) - x / (x ** 2 - 9)
print("ExC-i", same(e1, (5 * x + 6) / (2 * x ** 2)) and e1.subs(x, 1) == R(11, 2) and sp.expand(lcd(2 * x, x ** 2)) == 2 * x ** 2)
print("ExC-ii", same(e2, (x + 6) / ((x - 3) * (x + 3))) and e2.subs(x, 1) == -R(7, 8))
# Example D
e1 = x + 3 + 2 / (x - 1)
e2 = x / (x - 5) + 10 / (5 - x)
print("ExD-i", same(e1, (x ** 2 + 2 * x - 1) / (x - 1)) and e1.subs(x, 2) == 7 and sp.expand((x + 3) * (x - 1)) == x ** 2 + 2 * x - 3
      and sp.factor(x ** 2 + 2 * x - 1) == x ** 2 + 2 * x - 1)
print("ExD-ii", same(e2, (x - 10) / (x - 5)) and e2.subs(x, 6) == -4)
# mistakes
print("mist", sp.cancel(1 / x + 1 / x) == 2 / x and sp.factor(5 * x + 6) == 5 * x + 6)

# Practice
e = 7 * x / (x + 2) + 14 / (x + 2)
print("(a)", same(e, 7) and e.subs(x, 1) == 7)
e = (x ** 2 + 1) / (x - 4) - (8 * x - 15) / (x - 4)
print("(b)", same(e, x - 4) and e.subs(x, 5) == 1 and sp.factor(x ** 2 - 8 * x + 16) == (x - 4) ** 2)
print("(c-i)", sp.expand(lcd(4 * a ** 2 * b, 10 * a * b ** 2)) == 20 * a ** 2 * b ** 2)
print("(c-ii)", sp.expand(lcd(x ** 2 - 4, x ** 2 - 4 * x + 4)) == sp.expand((x - 2) ** 2 * (x + 2)))
print("(c-iii)", sp.expand(lcd(3 * x, x + 3)) == sp.expand(3 * x * (x + 3)))
e = 3 / (4 * x) + 5 / (6 * x ** 2)
print("(d)", same(e, (9 * x + 10) / (12 * x ** 2)) and e.subs(x, 1) == R(19, 12) and sp.expand(lcd(4 * x, 6 * x ** 2)) == 12 * x ** 2)
e = 4 / (x + 1) - 2 / x
print("(e)", same(e, 2 * (x - 1) / (x * (x + 1))) and e.subs(x, 1) == 0)
e = x / (x ** 2 - 16) + 3 / (x + 4)
print("(f)", same(e, 4 * (x - 3) / ((x - 4) * (x + 4))) and e.subs(x, 0) == R(3, 4))
e = x / (x - 2) - 6 / (2 - x)
print("(g)", same(e, (x + 6) / (x - 2)) and e.subs(x, 3) == 9)
e = 12 / (x - 3) + 12 / (x + 3)
print("(h)", same(e, 24 * x / (x ** 2 - 9)) and e.subs(x, 5) == R(15, 2) and R(120, 16) == R(15, 2))
