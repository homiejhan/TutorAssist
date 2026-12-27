#!/usr/bin/env python3
"""A1.9.3 Factoring x^2 + bx + c — recompute every factorization and factor-pair claim from the problem statement."""
import sympy as sp
from itertools import combinations_with_replacement

x, y, m, t, p = sp.symbols('x y m t p')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def fac_ok(expr, claimed):
    return same(expr, claimed) and sp.factor(expr) == sp.factor(claimed)

def pair(b, c):
    """integers (p, q) with p*q == c and p+q == b, or None."""
    for d in range(-abs(c), abs(c) + 1):
        if d != 0 and c % d == 0 and d + c // d == b:
            return (d, c // d)
    return None

# Key idea
print(fac_ok(x**2 + 9*x + 18, (x + 3)*(x + 6)) and pair(9, 18) is not None)
# Example A
print(fac_ok(x**2 + 11*x + 28, (x + 4)*(x + 7)) and sorted(pair(11, 28)) == [4, 7])
print([a + 28 // a for a in (1, 2, 4)] == [29, 16, 11])          # table sums
# Example B
print(fac_ok(x**2 - 9*x + 20, (x - 4)*(x - 5)) and sorted(pair(-9, 20)) == [-5, -4])
print([-1 - 20, -2 - 10, -4 - 5] == [-21, -12, -9])
# Example C
print(fac_ok(x**2 + 3*x - 28, (x - 4)*(x + 7)) and [-1 + 28, -2 + 14, -4 + 7] == [27, 12, 3])
print(fac_ok(x**2 - 2*x - 35, (x + 5)*(x - 7)) and [1 - 35, 5 - 7] == [-34, -2])
# Example D — not factorable over the integers
print(pair(6, 10) is None and sp.factor(x**2 + 6*x + 10) == x**2 + 6*x + 10 and [1 + 10, 2 + 5] == [11, 7])

# Practice
print(fac_ok(x**2 + 10*x + 21, (x + 3)*(x + 7)))                         # (a)
print(fac_ok(y**2 + 13*y + 36, (y + 4)*(y + 9)))                         # (b)
print(fac_ok(m**2 - 12*m + 32, (m - 4)*(m - 8)))                         # (c)
print(fac_ok(t**2 - 11*t + 30, (t - 5)*(t - 6)))                         # (d)
print(fac_ok(x**2 + 4*x - 32, (x - 4)*(x + 8)))                          # (e)
print(fac_ok(p**2 - 6*p - 27, (p + 3)*(p - 9)))                          # (f)
print(pair(7, 15) is None and sp.factor(x**2 + 7*x + 15) == x**2 + 7*x + 15 and [1 + 15, 3 + 5] == [16, 8])   # (g)
A = x**2 + 15*x + 54                                                     # (h)
print(fac_ok(A, (x + 6)*(x + 9)) and A.subs(x, 4) == 130 and 10*13 == 130)
