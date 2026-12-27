#!/usr/bin/env python3
"""A1.9.1 Factoring by GCF — recompute every GCF and factorization from the problem statement."""
import sympy as sp

x, y, a, b, m, n, t, k = sp.symbols('x y a b m n t k')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def gcf(*terms):
    g = terms[0]
    for u in terms[1:]:
        g = sp.gcd(g, u)
    return g

def factored_eq(expr, claimed):
    """claimed factorization multiplies back to expr AND equals sympy's full factorization up to sign/order."""
    return same(expr, claimed) and sp.factor(expr) == sp.factor(claimed)

# Key idea lines
print(sp.gcd(3*x**3, 6*x**2) == 3*x**2)
print(factored_eq(10*y**3 + 20*y**2 - 5*y, 5*y*(2*y**2 + 4*y - 1)))
print(factored_eq(-12*x - 8*x**2, -4*x*(3 + 2*x)))
print(same(7*(x - 3) - 2*x*(x - 3), (x - 3)*(7 - 2*x)))
print(sp.gcd(5*x**2, 7) == 1)
# Example A
print(gcf(12*x**4, 30*x**2) == 6*x**2)
print(gcf(8*a**3*b, 20*a**2*b**2) == 4*a**2*b)
print(gcf(9*m**2, 4*n**3) == 1)
print(sp.cancel(12*x**4/(6*x**2)) == 2*x**2 and sp.cancel(30*x**2/(6*x**2)) == 5 and sp.gcd(2*x**2, 5) == 1)
# Example B
print(gcf(14*y**4, 21*y**2) == 7*y**2 and factored_eq(14*y**4 + 21*y**2, 7*y**2*(2*y**2 + 3)))
print(gcf(6*x**3, 15*x**2, 9*x) == 3*x and factored_eq(6*x**3 - 15*x**2 + 9*x, 3*x*(2*x**2 - 5*x + 3)))
# Example C
print(gcf(8*x**3, 12*x) == 4*x and factored_eq(-8*x**3 - 12*x, -4*x*(2*x**2 + 3)))
# Example D
print(same(5*y*(y - 6) + 3*(y - 6), (y - 6)*(5*y + 3)) and same((y - 6)*(5*y + 3), 5*y**2 - 27*y - 18))
print(same(4*x*(x + 2) - (2 + x), (x + 2)*(4*x - 1)))

# Practice
print(gcf(16*x**3, 24*x**5) == 8*x**3)                                                       # (a)
print(gcf(15*a**2*b**3, 25*a*b**2, 35*a**3*b) == 5*a*b)                                      # (b)
print(factored_eq(9*t**2 - 6*t, 3*t*(3*t - 2)) and sp.factor(4*k**2 + 9) == 4*k**2 + 9)      # (c)
print(gcf(8*y**4, 12*y**3, 20*y**2) == 4*y**2 and factored_eq(8*y**4 + 12*y**3 - 20*y**2, 4*y**2*(2*y**2 + 3*y - 5)))  # (d)
print(factored_eq(-15*m**3 - 10*m**2, -5*m**2*(3*m + 2)))                                    # (e)
print(same(7*x*(x - 4) + 3*(x - 4), (x - 4)*(7*x + 3)) and same((x - 4)*(7*x + 3), 7*x**2 - 25*x - 12))  # (f)
print(same(6*n*(n + 5) - (5 + n), (n + 5)*(6*n - 1)))                                        # (g)
print(gcf(12*x**2, 8*x) == 4*x and factored_eq(12*x**2 + 8*x, 4*x*(3*x + 2)))                # (h)
