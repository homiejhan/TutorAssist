#!/usr/bin/env python3
"""A1.8.2 Adding and Subtracting Polynomials — recompute every result from the problem statement."""
import sympy as sp

x, y, a, m, n, t, b = sp.symbols('x y a m n t b')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

# Example A
print(same((3*x**2 - 5*x + 2) + (x**2 + 8*x - 7), 4*x**2 + 3*x - 5))
# Example B
print(same((6*y**3 + 2*y - 9) + (4*y**3 - y**2 + 5), 10*y**3 - y**2 + 2*y - 4))
# Example C
print(same((5*a**4 - 3*a + 2) - (2*a**4 + a**2 - 3*a - 6), 3*a**4 - a**2 + 8))
# Example D
profit = (-sp.Rational(1, 2)*x**2 + 60*x) - (12*x + 400)
print(same(profit, -sp.Rational(1, 2)*x**2 + 48*x - 400))
print(profit.subs(x, 40) == 720)
print(((-sp.Rational(1, 2)*x**2 + 60*x).subs(x, 40) == 1600) and ((12*x + 400).subs(x, 40) == 880))

# Practice
print(same(8*m**3 + 2*m - 5*m**3 + m, 3*m**3 + 3*m))                                   # (a)
print(same((4*x**2 + 7*x - 3) + (2*x**2 - 9*x + 8), 6*x**2 - 2*x + 5))                  # (b)
print(same((3*n**3 - n + 6) + (5*n**2 + n - 10), 3*n**3 + 5*n**2 - 4))                   # (c)
print(same((9*t**2 - 4*t) - (6*t**2 + 3*t), 3*t**2 - 7*t))                               # (d)
print(same((2*b**4 - 5*b**2 + 1) - (b**4 - 5*b**2 - 7), b**4 + 8))                       # (e)
print(same((x**2*y + 3*x*y - 4) - (-2*x**2*y + x*y + 4), 3*x**2*y + 2*x*y - 8))          # (f)
p = (-sp.Rational(1, 5)*x**2 + 50*x) - (18*x + 900)                                      # (g)
print(same(p, -sp.Rational(1, 5)*x**2 + 32*x - 900) and p.subs(x, 100) == 300)
# (h) closure of {0, 3x, -3x} under addition: check every pair (Holt Ch. 6 Extension, Example 2 method)
S = [sp.Integer(0), 3*x, -3*x]
closed = all(sp.expand(u + v) in [sp.expand(s) for s in S] for u in S for v in S)
print(closed is False and sp.expand(3*x + 3*x) == 6*x)
