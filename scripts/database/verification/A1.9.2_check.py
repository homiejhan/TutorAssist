#!/usr/bin/env python3
"""A1.9.2 Factoring by Grouping — recompute every factorization from the problem statement."""
import sympy as sp

x, y, a, m, n, t, p, q = sp.symbols('x y a m n t p q')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def fac_ok(expr, claimed):
    """claimed multiplies back to expr and is the complete factorization (sympy agrees)."""
    return same(expr, claimed) and sp.factor(expr) == sp.factor(claimed)

# Key idea / gold box lines
print(fac_ok(12*a**3 - 9*a**2 + 20*a - 15, (4*a - 3)*(3*a**2 + 5)))
print(fac_ok(3*x**2*(x - 5) + 2*(5 - x), (x - 5)*(3*x**2 - 2)))
print(same(-1*(x - 5), 5 - x))
print(same(-4*y + 6, -2*(2*y - 3)))
# Example A
print(fac_ok(8*x**3 + 12*x**2 + 2*x + 3, (2*x + 3)*(4*x**2 + 1)))
# Example B
print(fac_ok(6*y**3 - 9*y**2 - 4*y + 6, (2*y - 3)*(3*y**2 - 2)))
# Example C
print(fac_ok(2*a**3 - 10*a**2 + 15 - 3*a, (a - 5)*(2*a**2 - 3)))
# Example D
print(fac_ok(3*x**2 + 4*y + 6*x + 2*x*y, (x + 2)*(3*x + 2*y)))
print(sp.gcd(3*x**2, 4*y) == 1)   # "as written, grouping fails"

# Practice
print(fac_ok(x**3 + 5*x**2 + 2*x + 10, (x + 5)*(x**2 + 2)))                  # (a)
print(fac_ok(10*n**3 + 15*n**2 + 4*n + 6, (2*n + 3)*(5*n**2 + 2)))            # (b)
print(fac_ok(y**3 - 7*y**2 - 3*y + 21, (y - 7)*(y**2 - 3)))                  # (c)
print(fac_ok(12*t**3 - 8*t**2 - 15*t + 10, (3*t - 2)*(4*t**2 - 5)))          # (d)
print(fac_ok(x**3 - 4*x**2 + 8 - 2*x, (x - 4)*(x**2 - 2)))                   # (e)
print(fac_ok(2*p**2 + 3*q + 6*p + p*q, (p + 3)*(2*p + q)))                   # (f)
print(fac_ok(6*m**3 + 4*m**2 - 18*m - 12, 2*(3*m + 2)*(m**2 - 3)))           # (g)
V = x**3 + 3*x**2 + 4*x + 12                                                 # (h)
print(fac_ok(V, (x + 3)*(x**2 + 4)) and sp.cancel(V/(x + 3)) == x**2 + 4)
