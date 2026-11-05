#!/usr/bin/env python3
"""A1.9.6 Choosing a Factoring Method — recompute every complete factorization from the problem statement."""
import sympy as sp

x, y, a, b, m, n, t, p = sp.symbols('x y a b m n t p')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def fac_ok(expr, claimed):
    """claimed multiplies back to expr and equals sympy's complete factorization over Z."""
    return same(expr, claimed) and sp.factor(expr) == sp.factor(claimed)

def irreducible(expr):
    return sp.factor(expr) == sp.expand(expr)

# Key idea / gold box
print(irreducible(x**2 + 4) and irreducible(2*x**2 + 5*x + 4))
# Example A
print(fac_ok(3*x*(x**2 + 9), 3*x*(x**2 + 9)) and irreducible(x**2 + 9))
print(fac_ok((3*x + 12)*(x - 2), 3*(x + 4)*(x - 2)) and same((3*x + 12)*(x - 2), 3*x**2 + 6*x - 24))
print(fac_ok((x**2 - 25)*(x + 1), (x + 5)*(x - 5)*(x + 1)))
# Example B
print(fac_ok(-3*a*b**2 + 30*a*b - 75*a, -3*a*(b - 5)**2))
# Example C
print(fac_ok(5*n**4 - 20*n**3 - 60*n**2, 5*n**2*(n - 6)*(n + 2)))
print(fac_ok(6*x**3 + 21*x**2 + 9*x, 3*x*(2*x + 1)*(x + 3)) and same((2*x + 1)*(x + 3), 2*x**2 + 7*x + 3))
# Example D
print(fac_ok(2*y**5 - 32*y, 2*y*(y**2 + 4)*(y + 2)*(y - 2)))
print(fac_ok(x**3 - 3*x**2 - 4*x + 12, (x - 3)*(x + 2)*(x - 2)))
# Common-mistakes lines
print(same((x + 2)**2, x**2 + 4*x + 4) and same(2*x*4, 8*x))

# Practice
print(fac_ok(4*x**2*(x - 3), 4*x**2*(x - 3)) and fac_ok((5*x + 10)*(x + 2), 5*(x + 2)**2))   # (a)
print(fac_ok(2*x**2 + 20*x + 50, 2*(x + 5)**2))                                             # (b)
print(fac_ok(3*y**3 - 27*y, 3*y*(y + 3)*(y - 3)))                                           # (c)
print(fac_ok(4*m**3 - 4*m**2 - 24*m, 4*m*(m - 3)*(m + 2)))                                   # (d)
print(fac_ok(8*t**3 + 14*t**2 + 3*t, t*(2*t + 3)*(4*t + 1)))                                 # (e)
print(fac_ok(x**4 - 81, (x**2 + 9)*(x + 3)*(x - 3)))                                        # (f)
print(fac_ok(a**3 + 2*a**2 - 9*a - 18, (a + 2)*(a + 3)*(a - 3)))                             # (g)
print(fac_ok(-16*t**2 + 32*t + 48, -16*(t - 3)*(t + 1)) and irreducible(x**2 + 2*x + 5))     # (h)
print([1 + 5, -1 - 5] == [6, -6])                                                            # (h) factor-pair sums
