# PA.8.4 The Distributive Property — every expansion/factoring verified with sympy; arithmetic recomputed.
# Statement checked against Jacobs-EA Ch. 1 L. 9 p. 54: a(b + c) = ab + ac, a(b - c) = ab - ac, (b + c)a = ba + ca.
import sympy as sp
from fractions import Fraction as F
x, y, a, b, m, k, n, t = sp.symbols("x y a b m k n t")
eq = lambda u, v: sp.expand(u - v) == 0
# Key idea
print(8 * (6 + 4) == 8 * 6 + 8 * 4 == 80, 7 * 98 == 7 * 100 - 7 * 2 == 686, eq(-3 * (x - 4), -3 * x + 12), eq(-(x + 5), -x - 5), eq(6 * x + 15, 3 * (2 * x + 5)))
# Example A
print(9 * 47 == 9 * 40 + 9 * 7 == 423, 8 * 199 == 8 * 200 - 8 == 1592)
# Example B
print(eq(4 * (x + 7), 4 * x + 28), eq((y - 6) * 5, 5 * y - 30), eq(2 * (3 * a + 4 * b - 1), 6 * a + 8 * b - 2), 4 * (1 + 7) == 32, (10 - 6) * 5 == 20)
# Example C
print(eq(-3 * (x - 4), -3 * x + 12), eq(-(2 * m + 9), -2 * m - 9), eq(-5 * (-2 * k + 3), 10 * k - 15), -3 * (1 - 4) == 9, -5 * (-2 + 3) == -5)
# Example D
print(eq(6 * x + 15, 3 * (2 * x + 5)), eq(12 * y - 20, 4 * (3 * y - 5)), eq(7 * a + 7, 7 * (a + 1)), sp.gcd(6, 15) == 3, sp.gcd(12, 20) == 4)

# Practice
print(6 * 54 == 324, 4 * 98 == 392, 15 * F("1.2") == 18)
print(eq(3 * (x + 8), 3 * x + 24), eq(7 * (y - 2), 7 * y - 14), eq((n + 9) * 6, 6 * n + 54))
print(eq(-2 * (x + 5), -2 * x - 10), eq(-4 * (m - 3), -4 * m + 12), eq(-(3 * k - 7), -3 * k + 7))
print(eq(5 * (2 * a + 3 * b - 4), 10 * a + 15 * b - 20), eq(-6 * (-x + 2 * y - 1), 6 * x - 12 * y + 6), eq(sp.Rational(1, 2) * (8 * t - 6), 4 * t - 3))
print(eq(8 * x + 12, 4 * (2 * x + 3)), eq(9 * y - 27, 9 * (y - 3)), eq(5 * m + 5, 5 * (m + 1)), eq(14 * a - 21 * b, 7 * (2 * a - 3 * b)),
      sp.gcd(8, 12) == 4, sp.gcd(9, 27) == 9, sp.gcd(5, 5) == 5, sp.gcd(14, 21) == 7)
print(eq(7 * (x + 4), 7 * x + 28))
print(12 * (F("2.75") + F("1.25")) == 48, 12 * F("2.75") + 12 * F("1.25") == 48)
print(4 * (5 - 3) == 8, 4 * 5 - 12 == 8, 4 * 5 - 3 == 17)
