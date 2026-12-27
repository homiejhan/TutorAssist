"""Verification for A1.5.3 — Rate of Change and Slope. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x')


def rate(p, q):
    """rise/run from point p to point q, or None when the run is 0."""
    run = q[0] - p[0]
    return None if run == 0 else F(q[1] - p[1], run)


# Example A
days = [0, 2, 3, 7, 9]; hts = [4, 10, 14, 14, 17]
rates = [rate((days[i], hts[i]), (days[i + 1], hts[i + 1])) for i in range(4)]
print(rates == [F(3), F(4), F(0), F(3, 2)])
print(max(range(4), key=lambda i: rates[i]) == 1)              # fastest: days 2-3
print(10 + 4 == 14 and 14 + 2 * F(3, 2) == 17)
# the graph's pieces pass through the data points
pieces = [(3 * x + 4, 0, 2), (4 * x + 2, 2, 3), (sp.Integer(14), 3, 7), (sp.Rational(3, 2) * x + sp.Rational(7, 2), 7, 9)]
print(all(pc.subs(x, a) == dict(zip(days, hts))[a] and pc.subs(x, b) == dict(zip(days, hts))[b] for pc, a, b in pieces))
# Example B
print(rate((-1, 4), (3, -2)) == F(-3, 2) and rate((3, -2), (-1, 4)) == F(-3, 2))
print(all((-sp.Rational(3, 2) * x + sp.Rational(5, 2)).subs(x, a) == b for a, b in [(-1, 4), (3, -2), (1, 1)]))
# Example C
print(rate((-2, -3), (3, -3)) == 0 and rate((2, -1), (2, 3)) is None)
# Example D
print(abs(-4) > F(1, 2) and F(1, 8) > F(1, 12))
print(round(float(F(1, 8)), 3) == 0.125 and round(float(F(1, 12)), 3) == 0.083)

# Practice
t = [0, 5, 15, 20, 30]; T = [80, 65, 50, 50, 41]
r = [rate((t[i], T[i]), (t[i + 1], T[i + 1])) for i in range(4)]
print(r == [F(-3), F(-3, 2), F(0), F(-9, 10)])                   # (a)
print(min(range(4), key=lambda i: r[i]) == 0)                   # fastest fall: first interval
print(rate((-3, -2), (1, 4)) == F(3, 2))                        # (b)
print(all((sp.Rational(3, 2) * x + sp.Rational(5, 2)).subs(x, a) == b for a, b in [(-3, -2), (1, 4)]))  # (b) graph passes through
print(rate((-2, 3), (4, -1)) == F(-2, 3))                       # (c)
print(all((-sp.Rational(2, 3) * x + sp.Rational(5, 3)).subs(x, a) == b for a, b in [(-2, 3), (4, -1)]))  # (c) graph
print(rate((0, -4), (6, -1)) == F(1, 2) and rate((6, -1), (0, -4)) == F(1, 2))  # (d)
print(rate((2, 5), (-3, 5)) == 0 and rate((4, 1), (4, -6)) is None)  # (e)
print(rate((1, 1), (3, 0)) == F(-1, 2) and rate((1, 1), (3, 0)) < 0)  # (f iv)
print(abs(F(-5, 2)) == F(5, 2) and F(5, 2) > 2)                  # (g)
print(F(2, 24) == F(1, 12) and F(3, 30) == F(1, 10) and F(1, 10) > F(1, 12))  # (h)
print(round(float(F(1, 12)), 3) == 0.083 and float(F(1, 10)) == 0.1)
