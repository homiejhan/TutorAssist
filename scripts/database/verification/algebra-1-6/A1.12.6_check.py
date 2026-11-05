"""A1.12.6 The Discriminant — discriminants, solution counts, k values and heights recomputed."""
from sympy import symbols, Rational, solve, Eq, discriminant, Poly, N

x, t, k = symbols('x t k', real=True)

def disc(expr):
    return discriminant(Poly(expr, x))

def count(expr, v=x):
    return len(solve(expr, v))

# Example A
print(disc(2*x**2 + 7*x + 3) == 25, count(2*x**2 + 7*x + 3) == 2, sorted(solve(2*x**2 + 7*x + 3, x)) == [-3, -Rational(1, 2)])
print(disc(4*x**2 - 12*x + 9) == 0, count(4*x**2 - 12*x + 9) == 1, solve(4*x**2 - 12*x + 9, x) == [Rational(3, 2)])
print(disc(x**2 + 3*x + 4) == -7, count(x**2 + 3*x + 4) == 0)
# Example B
print(disc(3*x**2 - 5*x + 1) == 13, count(3*x**2 - 5*x + 1) == 2)
print(disc(-x**2 + 6*x - 10) == -4, count(-x**2 + 6*x - 10) == 0, (-x**2 + 6*x - 10).subs(x, 3) == -1)
# Example C
print(sorted(solve(Eq(discriminant(Poly(x**2 + k*x + 16, x)), 0), k)) == [-8, 8])
# Example D
hD = -16*t**2 + 30*t + 4
print(discriminant(Poly(hD - 20, t)) == -124, count(hD - 20, t) == 0, round(float(N(hD.subs(t, Rational(15, 16)))), 1) == 18.1)
# gold box
print(discriminant(Poly(5*x**2 - 2*x + 3, x)) == -56)

# Practice
print(disc(x**2 - 8*x + 16) == 0, count(x**2 - 8*x + 16) == 1)                 # (a)
print(disc(2*x**2 + 3*x - 5) == 49, count(2*x**2 + 3*x - 5) == 2)              # (b)
print(disc(x**2 + 2*x + 7) == -24, count(x**2 + 2*x + 7) == 0)                 # (c)
print(disc(7*x**2 - 3*x + 2) == -47, count(7*x**2 - 3*x + 2) == 0, solve(Eq(7*x**2, 3*x - 2), x) == [])  # (d)
print(disc(3*x**2 - 4*x - 2) == 40, count(3*x**2 - 4*x - 2) == 2, disc(-x**2 + 2*x - 1) == 0, count(-x**2 + 2*x - 1) == 1)  # (e)
print(sorted(solve(Eq(discriminant(Poly(x**2 + k*x + 25, x)), 0), k)) == [-10, 10])  # (f)
hg = -16*t**2 + 64*t
print(discriminant(Poly(hg - 70, t)) == -384, count(hg - 70, t) == 0, hg.subs(t, 2) == 64)  # (g)
