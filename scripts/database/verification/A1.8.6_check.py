#!/usr/bin/env python3
"""A1.8.6 Dividing Polynomials — recompute every quotient and remainder from the problem statement."""
import sympy as sp

x, y, a, b, m, n = sp.symbols('x y a b m n')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def divcheck(dividend, divisor, q_expected, r_expected, var=x):
    q, r = sp.div(sp.Poly(dividend, var), sp.Poly(divisor, var))
    return same(q.as_expr(), q_expected) and same(r.as_expr(), r_expected) and same(divisor*q_expected + r_expected, dividend)

# Key idea / Example A (monomial division)
print(same(sp.cancel((12*x**4 - 8*x**3 + 6*x**2)/(2*x**2)), 6*x**2 - 4*x + 3))
print(same(sp.cancel((15*a**3*b**2 - 10*a**2*b + 5*a*b)/(5*a*b)), 3*a**2*b - 2*a + 1))
# Key idea rectangle: (x+2)(3x+5) = 3x^2 + 11x + 10
print(divcheck(3*x**2 + 11*x + 10, x + 2, 3*x + 5, 0))
# Example B
print(divcheck(3*x**2 + 14*x + 8, x + 4, 3*x + 2, 0))
# Example C
print(divcheck(x**2 + 5*x - 3, x - 2, x + 7, 11))
# Example D
print(divcheck(4*x**3 - 7*x + 5, 2*x - 1, 2*x**2 + x - 3, 2))
# intermediate lines quoted in Example D
print(same(2*x**2*(2*x - 1), 4*x**3 - 2*x**2) and same(x*(2*x - 1), 2*x**2 - x) and same(-3*(2*x - 1), -6*x + 3))

# Practice
print(same(sp.cancel((18*y**5 - 12*y**3 + 6*y**2)/(6*y**2)), 3*y**3 - 2*y + 1))                     # (a)
print(same(sp.cancel((20*m**3*n**2 - 15*m**2*n**3 + 5*m*n)/(5*m*n)), 4*m**2*n - 3*m*n**2 + 1))      # (b)
print(divcheck(x**2 + 9*x + 20, x + 5, x + 4, 0))                                                   # (c)
print(divcheck(6*x**2 - 7*x - 20, 2*x - 5, 3*x + 4, 0))                                             # (d)
print(divcheck(x**2 - 3*x + 7, x - 1, x - 2, 5))                                                    # (e)
print(divcheck(2*x**3 + 5*x**2 - 4*x - 15, x + 3, 2*x**2 - x - 1, -12))                              # (f)
print(divcheck(x**3 - 27, x - 3, x**2 + 3*x + 9, 0))                                                # (g)
print(divcheck(3*x**2 + 17*x + 10, x + 5, 3*x + 2, 0))                                              # (h)
