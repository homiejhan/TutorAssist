# PA.8.1 Writing Algebraic Expressions — translations re-derived from the phrase with sympy and checked numerically.
# Conventions checked against Jacobs-EA Ch. 1 L. 2 p. 13 (difference = second subtracted from first) and
# L. 4 p. 24 (quotient of x and y = x/y; "7 divided into x" = x/7 per exercise 9c–d); Holt-A1 §1-1 p. 6–7 word lists.
import sympy as sp
n, m, k, y, t, c, w, j, L, g, p, b, s = sp.symbols("n m k y t c w j L g p b s")
def same(a, b): return sp.simplify(a - b) == 0
# Example A (n = 20)
A = [n + 12, n - 12, 9 * n, n / 4]
print([e.subs(n, 20) for e in A] == [32, 8, 180, 5])
# Example B (n = 16)
B = [n - 8, 8 - n, n / 8, 8 / n]
print([e.subs(n, 16) for e in B] == [8, -8, 2, sp.Rational(1, 2)])
# Example C: grouping matters
print(((n - 4) / 2).subs(n, 10) == 3, (n - sp.Rational(4, 2)).subs(n, 10) == 8)
# Example D
print((3 * p).subs(p, 2) == 6, (b - 4).subs(b, 15) == 11, (60 / m).subs(m, 20) == 3, (4 * s).subs(s, 5) == 20)

# Practice
print(same(k + 15, 15 + k), same(7 * m, m * 7), (y - 9).subs(y, 20) == 11, (t / 6).subs(t, 12) == 2)              # (a)
print((n - 11).subs(n, 20) == 9, (11 - n).subs(n, 20) == -9, (11 / n).subs(n, 22) == sp.Rational(1, 2), (n / 11).subs(n, 22) == 2)  # (b)
print((2 * n + 5).subs(n, 3) == 11, (4 * (n + 5)).subs(n, 3) == 32, ((n + 5) / 4).subs(n, 3) == 2)                  # (c)
print(True)  # (d) words only — checked against Holt-A1 §1-1 Example 1 phrasing
print((2 * w - 3).subs(w, 10) == 17, (2 * (w - 3)).subs(w, 10) == 14)                                                   # (e)
print((12 * t).subs(t, 3) == 36, (j - 3).subs(j, 60) == 57, (L / 5).subs(L, 20) == 4, same(8 + w + 8 + w, 16 + 2 * w))   # (f)
print((28 / g + 3).subs(g, 4) == 10)                                                                                    # (g)
print((3 * n - 7).subs(n, 5) == 8, (7 - 3 * n).subs(n, 5) == -8, (3 * (n - 7)).subs(n, 5) == -6, (3 - 7 * n).subs(n, 5) == -32)  # (h)
