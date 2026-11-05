#!/usr/bin/env python3
"""A1.9.5 Factoring Special Products — recompute every factorization and every 'is it a special product' claim."""
import sympy as sp

x, y, a, b, m, n, t, p, q = sp.symbols('x y a b m n t p q')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

def fac_ok(expr, claimed):
    return same(expr, claimed) and sp.factor(expr) == sp.factor(claimed)

def is_perfect_square_trinomial(expr, var):
    P = sp.Poly(expr, var)
    if P.degree() != 2:
        return False
    f = sp.factor(expr)
    return isinstance(f, sp.Pow) and f.exp == 2

def irreducible_over_Z(expr):
    return sp.factor(expr) == sp.expand(expr)

# Key idea lines
print(same(2*(3*x)*2, 12*x) and fac_ok(9*x**2 + 12*x + 4, (3*x + 2)**2))
print(fac_ok(4*x**2 - 9, (2*x + 3)*(2*x - 3)))
print(same(2*x*4, 8*x) and not is_perfect_square_trinomial(x**2 + 9*x + 16, x))
# Example A
print(fac_ok(x**2 + 16*x + 64, (x + 8)**2))
print(fac_ok(9*y**2 - 30*y + 25, (3*y - 5)**2))
print(not is_perfect_square_trinomial(4*x**2 + 14*x + 9, x) and same(2*(2*x)*3, 12*x) and irreducible_over_Z(4*x**2 + 14*x + 9))
# Example B
print(fac_ok(x**2 - 121, (x + 11)*(x - 11)))
print(fac_ok(25*a**4 - 36*b**2, (5*a**2 + 6*b)*(5*a**2 - 6*b)))
print(irreducible_over_Z(x**2 + 49))
print(irreducible_over_Z(y**6 - 10) and not sp.sqrt(10).is_rational)
# Example C
A = 16*x**2 + 40*x + 25
print(fac_ok(A, (4*x + 5)**2) and same(4*(4*x + 5), 16*x + 20) and (16*x + 20).subs(x, 5) == 100 and A.subs(x, 5) == 625 == 25**2)
# Example D
print(fac_ok(1 - 4*x**2, (1 + 2*x)*(1 - 2*x)))
print(fac_ok(x**4 - 16, (x**2 + 4)*(x + 2)*(x - 2)))

# Practice
print(fac_ok(x**2 + 14*x + 49, (x + 7)**2))                                  # (a)
print(fac_ok(4*m**2 - 20*m + 25, (2*m - 5)**2))                              # (b)
print(fac_ok(y**2 - 64, (y + 8)*(y - 8)))                                    # (c)
print(fac_ok(49*p**2 - 100*q**2, (7*p + 10*q)*(7*p - 10*q)))                 # (d)
print(fac_ok(9*t**4 - 1, (3*t**2 + 1)*(3*t**2 - 1)))                         # (e)
print(not is_perfect_square_trinomial(x**2 + 6*x + 36, x) and irreducible_over_Z(x**2 + 6*x + 36) and irreducible_over_Z(25*n**2 + 4))  # (f)
print(fac_ok(81 - x**4, (9 + x**2)*(3 + x)*(3 - x)))                         # (g)
B = 36*x**2 + 60*x + 25                                                      # (h)
print(fac_ok(B, (6*x + 5)**2) and same(4*(6*x + 5), 24*x + 20) and (24*x + 20).subs(x, 2) == 68 and B.subs(x, 2) == 289 == 17**2)
