#!/usr/bin/env python3
"""A1.8.5 Special Products of Binomials — recompute every result from the problem statement."""
import sympy as sp

x, y, a, b, m, n, t, p, q, w, k = sp.symbols('x y a b m n t p q w k')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

# Key idea identities and mental-math lines
print(same((a + b)**2, a**2 + 2*a*b + b**2) and same((a - b)**2, a**2 - 2*a*b + b**2) and same((a + b)*(a - b), a**2 - b**2))
print((20 + 5)**2 == 625 and 52*48 == 2500 - 4)
# Example A
print(same((x + 7)**2, x**2 + 14*x + 49))
print(same((2*m + 5*n)**2, 4*m**2 + 20*m*n + 25*n**2))
# Example B
print(same((3*y - 4)**2, 9*y**2 - 24*y + 16))
print(same((5 - t**2)**2, 25 - 10*t**2 + t**4))
# Example C
print(same((x + 9)*(x - 9), x**2 - 81))
print(same((2*p**2 + 3*q)*(2*p**2 - 3*q), 4*p**4 - 9*q**2))
print(same((8 - w)*(8 + w), 64 - w**2))
# Example D
print(29**2 == 841 and (30 - 1)**2 == 900 - 60 + 1 and 29*30 - 29 == 841)
print(53*47 == 2491 and 2500 - 9 == 2491)

# Practice
print(same((x + 8)**2, x**2 + 16*x + 64))                             # (a)
print(same((4*a + 3*b)**2, 16*a**2 + 24*a*b + 9*b**2))                # (b)
print(same((y - 6)**2, y**2 - 12*y + 36))                             # (c)
print(same((2*k - 7*m)**2, 4*k**2 - 28*k*m + 49*m**2))                # (d)
print(same((n + 11)*(n - 11), n**2 - 121))                            # (e)
print(same((5*x**2 + 2*y)*(5*x**2 - 2*y), 25*x**4 - 4*y**2))          # (f)
print(41**2 == 1681 and 1600 + 80 + 1 == 1681 and 62*58 == 3596 and 3600 - 4 == 3596)   # (g)
unc = (x + 3)**2 - (x - 3)**2                                         # (h)
print(same(unc, 12*x) and unc.subs(x, 10) == 120 and 13**2 - 7**2 == 120)
