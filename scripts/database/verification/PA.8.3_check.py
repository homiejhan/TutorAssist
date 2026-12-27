# PA.8.3 Properties of Operations — numeric results recomputed; property identities verified with sympy for symbols.
# Statements checked against Jacobs-EA Ch. 5 L. 4 p. 201 (commutative/associative wording) and Ch. 1 L. 6 pp. 33–34 (zero and one).
import sympy as sp
from fractions import Fraction as F
a, b, c, x, y, n, m, k, p, r, t, w, d = sp.symbols("a b c x y n m k p r t w d")
eq = lambda u, v: sp.simplify(u - v) == 0
# Properties as identities
print(eq(a + b, b + a), eq(a * b, b * a), eq((a + b) + c, a + (b + c)), eq((a * b) * c, a * (b * c)), eq(x + 0, x), eq(x * 1, x), eq(x * 0, 0))
# Example A
print(18 + 47 + 32 + 3 == 100, (18 + 32) + (47 + 3) == 100)
# Example B
print(4 * 17 * 25 == 1700, (4 * 25) * 17 == 1700, F("0.5") * 13 * 2 == 13)
# Example C
print(eq(5 * (3 * y), 15 * y), eq((n + 9) + 4, n + 13), eq(7 + m + 0, m + 7), eq(1 * 6 * k, 6 * k), (5 * (3 * 2)) == 30, (1 + 9) + 4 == 14)
# Example D
print(eq(8 + x, x + 8), eq((2 * 5) * w, 2 * (5 * w)), eq(0 + 3 * t, 3 * t), eq(d * 0, 0), (9 - 2) != (2 - 9), sp.solve(sp.Eq(9 - y, y - 9), y) == [9])
# Key idea numbers
print(4 + 37 + 6 == 47, 5 * 23 * 2 == 230, eq(3 * (4 * x), 12 * x), eq((2 * x + 1) + 7, 2 * x + 8), 9 - 4 != 4 - 9, F(8, 2) != F(2, 8))

# Practice
print(23 + 48 + 7 + 2 == 80, 5 * 19 * 2 == 190, 8 * 7 * 125 == 7000, F("1.5") + F("2.8") + F("0.5") + F("0.2") == 5)
print(eq(6 + 2 * k, 2 * k + 6), eq(r * 9, 9 * r), eq((m + 3) + 11, m + 14), eq(4 * (7 * p), 28 * p))
print(eq(3 * (8 * x), 24 * x), eq((y + 5) + 15, y + 20), eq(12 * w + 0, 12 * w), eq((t * 1) * 0, 0))
print(eq(5 + (x + 2), (5 + x) + 2), eq(m * 1, m), eq(3 * n * 4, 3 * 4 * n), eq(0 * (k + 7), 0), 14 + 0 == 14)
print((3 - 1) != (1 - 3), eq((a * b) * c, a * (b * c)), eq(a / 1, a), (10 - 5) - 2 == 3, 10 - (5 - 2) == 7)
print(eq(2 * x * 5, 10 * x), eq((x + 6) + 4, x + 10))
print(F("2.75") + F("0.25") + F("6.40") + F("3.60") == 13)
print(F(F(24, 6), 2) == 2, F(24, F(6, 2)) == 8)
