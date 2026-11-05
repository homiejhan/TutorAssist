#!/usr/bin/env python3
"""A1.8.4 Multiplying Binomials and Polynomials — recompute every result from the problem statement."""
import sympy as sp

x, y, a, b, m, p, q, t = sp.symbols('x y a b m p q t')

def same(lhs, rhs):
    return sp.expand(lhs - rhs) == 0

# Key idea
print(same((x + 3)*(x + 2), x**2 + 5*x + 6))
print(same((x + 5)**2, x**2 + 10*x + 25))
# Example A
print(same((x + 4)*(x - 7), x**2 - 3*x - 28) and ((x + 4)*(x - 7)).subs(x, 1) == -30)
# Example B
print(same((3*a - 2*b)*(2*a + 5*b), 6*a**2 + 11*a*b - 10*b**2))
# Example C — rectangle cells and total
cells = [2*x*x**2, 2*x*(-4*x), 2*x*5, 3*x**2, 3*(-4*x), 15]
print([sp.expand(c) for c in cells] == [2*x**3, -8*x**2, 10*x, 3*x**2, -12*x, 15])
print(same((2*x + 3)*(x**2 - 4*x + 5), 2*x**3 - 5*x**2 - 2*x + 15))
# Example D — vertical rows and total
print(same(-5*(x**3 + 3*x - 1), -5*x**3 - 15*x + 5))
print(same(2*x*(x**3 + 3*x - 1), 2*x**4 + 6*x**2 - 2*x))
print(same((2*x - 5)*(x**3 + 3*x - 1), 2*x**4 - 5*x**3 + 6*x**2 - 17*x + 5))
print(((2*x - 5)*(x**3 + 3*x - 1)).subs(x, 1) == -9)

# Practice
print(same((x + 6)*(x + 2), x**2 + 8*x + 12))                                  # (a)
print(same((y - 5)*(y + 3), y**2 - 2*y - 15))                                  # (b)
print(same((2*m + 7)*(3*m - 1), 6*m**2 + 19*m - 7))                            # (c)
print(same((4*p - 3*q)*(2*p - 5*q), 8*p**2 - 26*p*q + 15*q**2))                # (d)
print(same((x + 3)*(x**2 - 2*x + 6), x**3 + x**2 + 18))                        # (e)
print(same((3*t - 2)*(2*t**2 + t - 4), 6*t**3 - t**2 - 14*t + 8))              # (f)
print(same((2*x - 1)*(x**3 - 3*x + 2), 2*x**4 - x**3 - 6*x**2 + 7*x - 2))      # (g)
total = (x + 4)*(x + 8)                                                        # (h)
frame = total - x*(x + 4)
print(same(total, x**2 + 12*x + 32) and same(frame, 8*x + 32) and frame.subs(x, 6) == 80 and 10*14 - 6*10 == 80)
