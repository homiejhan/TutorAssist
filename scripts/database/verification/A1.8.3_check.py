#!/usr/bin/env python3
"""A1.8.3 Multiplying a Polynomial by a Monomial — recompute every result from the problem statement."""
import sympy as sp
from sympy import Rational as R

x, y, a, b, p, q, m, n, t = sp.symbols('x y a b p q m n t')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

# Example A
print(same((4*x**3)*(-6*x**2), -24*x**5))
print(same((-2*a**2*b)*(5*a*b**4), -10*a**3*b**5))
print(same((R(1, 3)*p**2*q)*(6*p*q**3)*(2*q), 4*p**3*q**5))
# degree checks quoted in Example A
print(sp.Poly(a**2*b, a, b).total_degree() + sp.Poly(a*b**4, a, b).total_degree() == sp.Poly(a**3*b**5, a, b).total_degree() == 8)
print(sp.Poly(p**2*q, p, q).total_degree() + sp.Poly(p*q**3, p, q).total_degree() + sp.Poly(q, p, q).total_degree() == 8)
# Example B
print(same(-3*x*(2*x**2 - 5*x + 4), -6*x**3 + 15*x**2 - 12*x))
print(same(2*a*b**2*(3*a**2 - a*b + 4*b), 6*a**3*b**2 - 2*a**2*b**3 + 8*a*b**3))
print((-3*x*(2*x**2 - 5*x + 4)).subs(x, 1) == -3)
# Example C
print(same(4*y**2*(3*y - 2) - y*(5*y**2 + 7), 7*y**3 - 8*y**2 - 7*y))
print((4*y**2*(3*y - 2) - y*(5*y**2 + 7)).subs(y, 1) == -8)
# Example D
A = R(1, 2)*(4*x)*(x + 6)
print(same(A, 2*x**2 + 12*x) and A.subs(x, 5) == 110 and R(1, 2)*20*11 == 110)

# Practice
print(same((7*m**4)*(-3*m**2), -21*m**6))                                            # (a)
print(same((-2*x**2*y**3)*(-5*x*y**2), 10*x**3*y**5))                                # (b)
print(same((R(2, 3)*a**3*b)*(9*a*b**2)*(a**2), 6*a**6*b**3))                         # (c)
print(same(4*(3*n**2 - 2*n + 7), 12*n**2 - 8*n + 28))                                # (d)
print(same(-5*t**2*(2*t**3 - t + 6), -10*t**5 + 5*t**3 - 30*t**2))                   # (e)
print(same(3*x*y*(4*x**2 - 2*x*y + y**2), 12*x**3*y - 6*x**2*y**2 + 3*x*y**3))       # (f)
print(same(2*x**2*(5*x - 3) - 3*x*(x**2 + 2*x), 7*x**3 - 12*x**2))                    # (g)
area = 5*x*(3*x + 8)                                                                 # (h)
print(same(area, 15*x**2 + 40*x) and area.subs(x, 3) == 255 and 15*17 == 255)
