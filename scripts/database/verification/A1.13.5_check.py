#!/usr/bin/env python3
"""A1.13.5 Comparing Functions — recompute every rate of change, key feature and comparison
from the problem statements (Holt-A1 §9-5: average rate of change over [x1,x2] = (y2-y1)/(x2-x1))."""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x')


def rates(pairs):
    return [(F(pairs[i + 1][1]) - F(pairs[i][1])) / (F(pairs[i + 1][0]) - F(pairs[i][0])) for i in range(len(pairs) - 1)]


def avg(expr, a, b):
    return sp.nsimplify((expr.subs(x, b) - expr.subs(x, a)) / (b - a))


# Example A
print("ExA-1", rates([(0, 3), (2, 7), (3, 9), (7, 17)]) == [2, 2, 2] and 2 * 7 + 3 == 17)
print("ExA-2", rates([(0, 1), (1, 3), (2, 9), (4, 81)]) == [2, 6, 36] and 3 ** 4 == 81)
# Example B
print("ExB", rates([(0, 40), (1, 55), (2, 70), (3, 85), (4, 100)]) == [15] * 4 and rates([(0, 25), (1, 45), (2, 65), (3, 85)]) == [20] * 3
      and 15 * 4 + 40 == 100 and 20 * 3 + 25 == 85)
# Example C
A = sp.Rational(-1, 2) * x ** 2 + 4 * x
vx = -4 / (2 * -0.5)
print("ExC-A", vx == 4 and A.subs(x, 4) == 8 and sorted(sp.solve(A, x)) == [0, 8] and avg(A, 0, 2) == 3 and A.subs(x, 8) == 0)
B = sp.Rational(-2, 3) * x ** 2 + 4 * x  # Ben's parabola (vertex (3,6), roots 0,6)
tab = {k: B.subs(x, k) for k in range(7)}
print("ExC-B", [round(float(tab[k]), 2) for k in range(7)] == [0, 3.33, 5.33, 6, 5.33, 3.33, 0] and tab[3] == 6
      and sorted(sp.solve(B, x)) == [0, 6] and round(5.33 / 2, 2) == 2.67 and round(float(avg(B, 0, 2)), 2) == 2.67)
# Example D
pa = lambda t: 40 * t + 300
pb = lambda t: 300 * 1.08 ** t
print("ExD-table", [pa(t) for t in (5, 10, 13, 14, 20)] == [500, 700, 820, 860, 1100]
      and [round(pb(t)) for t in (5, 10, 13, 14, 20)] == [441, 648, 816, 881, 1398])
print("ExD-cross", pb(13) < pa(13) and pb(14) > pa(14))
print("ExD-rates", round((pb(5) - pb(0)) / 5) == 28 and round((pb(20) - pb(15)) / 5) == 89)
# gold
E = 2 ** x
print("gold", avg(E, 0, 3) == sp.Rational(7, 3) and avg(E, 3, 5) == 12 and E.subs(x, 3) - 1 == 7 and 32 - 8 == 24)
# mistakes
print("mist", F(17 - 9, 7 - 3) == 2)

# Practice
print("(a-i)", rates([(1, 5), (3, 11), (4, 14), (8, 26)]) == [3, 3, 3])
print("(a-ii)", rates([(0, 2), (1, 3), (3, 11), (5, 27)]) == [1, 4, 8])
print("(b)", rates([(0, 120), (1, 150), (2, 180), (3, 210)]) == [30] * 3 and 30 * 3 + 120 == 210)
G = 3 * 2 ** x
print("(c)", G.subs(x, 0) == 3 and G.subs(x, 4) == 48 and G.subs(x, 6) == 192 and avg(G, 0, 4) == sp.Rational(45, 4) and float(avg(G, 0, 4)) == 11.25 and avg(G, 4, 6) == 72)
rA = (F("204.8") - 50) / 6
y6 = 60 * 1.2 ** 6
print("(d)", rA == F("25.8") and F("154.8") / 6 == rA and round(y6, 2) == 179.16 and round((y6 - 60) / 6, 2) == 19.86 and round((y6 - 60) / 6, 1) == 19.9)
AA = -x ** 2 + 6 * x
BB = sp.Rational(-1, 5) * x ** 2 + 2 * x
print("(e-A)", -6 / (2 * -1) == 3 and AA.subs(x, 3) == 9 and sorted(sp.solve(AA, x)) == [0, 6] and AA.subs(x, 1) == 5 and avg(AA, 0, 1) == 5)
print("(e-B)", sp.Rational(-2) / (2 * sp.Rational(-1, 5)) == 5 and BB.subs(x, 5) == 5 and sorted(sp.solve(BB, x)) == [0, 10] and BB.subs(x, 1) == sp.Rational(9, 5) and avg(BB, 0, 1) == sp.Rational(9, 5) and sp.factor(BB) == sp.factor(sp.Rational(-1, 5) * x * (x - 10)))
print("(f)", E.subs(x, 0) == 1 and E.subs(x, 2) == 4 and E.subs(x, 4) == 16 and avg(E, 0, 2) == sp.Rational(3, 2) and avg(E, 2, 4) == 6)
sa = lambda t: 2000 * t + 40000
sb = lambda t: 40000 * 1.04 ** t
print("(g)", sa(5) == 50000 and round(sb(5)) == 48666 and round(1.04 ** 5, 5) == 1.21665 and sa(5) > sb(5)
      and sa(15) == 70000 and round(sb(15)) == 72038 and round(1.04 ** 15, 5) == 1.80094 and sb(15) > sa(15)
      and sa(12) == 64000 and round(sb(12)) == 64041 and sb(11) < sa(11) and sb(12) > sa(12))
# (h) conceptual: average rate of a b^x over [x, x+1] = a b^x (b-1) — verified symbolically; argument checked against
# Holt-A1 §9-5 Example 4 ("plan B results in more homes than plan A by ever-increasing amounts")
a, b = sp.symbols('a b', positive=True)
print("(h)", sp.simplify((a * b ** (x + 1) - a * b ** x) / 1 - a * b ** x * (b - 1)) == 0)
