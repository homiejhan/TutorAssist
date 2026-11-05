"""A1.12.2 Solving Quadratic Equations by Factoring — every equation solved from its statement."""
from sympy import symbols, Rational, solve, Eq, factor, expand

x, w, n, l = symbols('x w n l', real=True)

def sols(eq, v=x):
    return sorted(solve(eq, v))

# Examples
print(sols(Eq((x + 2)*(3*x - 5), 0)) == [-2, Rational(5, 3)])                       # A
print(sols(Eq(x**2 - 3*x - 10, 0)) == [-2, 5], factor(x**2 - 3*x - 10) == (x - 5)*(x + 2))   # B(i)
print(sols(Eq(x**2 + 6*x, -9)) == [-3], factor(x**2 + 6*x + 9) == (x + 3)**2)       # B(ii)
print(sols(Eq(2*x**2 + 7*x, 4)) == [-4, Rational(1, 2)], expand((2*x - 1)*(x + 4)) == 2*x**2 + 7*x - 4)  # C(i)
print(sols(Eq(3*x**3, 12*x)) == [-2, 0, 2], factor(3*x**3 - 12*x) == 3*x*(x - 2)*(x + 2))  # C(ii)
print(sols(Eq(w*(w + 3), 54), w) == [-9, 6], 6 * 9 == 54)                           # D
# gold / mistakes
print(sols(Eq(x*(x + 2), 8)) == [-4, 2], sols(Eq(3*x**3, 12*x)) != sols(Eq(x**2, 4)))

# Practice
print(sols(Eq((x - 4)*(x + 9), 0)) == [-9, 4])                                       # (a)
print(sols(Eq(x*(5*x + 2), 0)) == [-Rational(2, 5), 0])                              # (b)
print(sols(Eq(x**2 + 9*x + 14, 0)) == [-7, -2], factor(x**2 + 9*x + 14) == (x + 2)*(x + 7))  # (c)
print(sols(Eq(x**2 - 5*x, 24)) == [-3, 8], factor(x**2 - 5*x - 24) == (x - 8)*(x + 3))       # (d)
print(sols(Eq(4*x**2, 12*x - 9)) == [Rational(3, 2)], factor(4*x**2 - 12*x + 9) == (2*x - 3)**2)  # (e)
print(sols(Eq(x**3 - 25*x, 0)) == [-5, 0, 5], factor(x**3 - 25*x) == x*(x - 5)*(x + 5), 5**3 - 25*5 == 0, (-5)**3 - 25*(-5) == 0)  # (f)
print(sols(Eq(n*(n + 1), 132), n) == [-12, 11], 11 * 12 == 132)                       # (g)
print(sols(Eq(l*(l - 4), 96), l) == [-8, 12], 12 * 8 == 96)                           # (h)
