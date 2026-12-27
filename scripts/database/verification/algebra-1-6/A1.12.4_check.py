"""A1.12.4 Completing the Square — every equation, completed square and vertex form recomputed."""
from sympy import symbols, Rational, solve, Eq, sqrt, simplify, expand, N, Poly

x, y, w = symbols('x y w', real=True)

def sols(eq, v=x):
    return sorted(solve(eq, v))

def same(a, b):
    return simplify(a - b) == 0

def vertex(f):
    a, b, c = Poly(f, x).all_coeffs()
    h = Rational(-b, 2 * a)
    return (h, f.subs(x, h))

# Example A
print(expand((x + 6)**2) == x**2 + 12*x + 36, expand((x - Rational(7, 2))**2) == x**2 - 7*x + Rational(49, 4))
# Example B
print(sols(Eq(x**2 + 6*x, 16)) == [-8, 2])
sB = sols(Eq(x**2 - 4*x - 3, 0))
print(same(sB[1], 2 + sqrt(7)), same(sB[0], 2 - sqrt(7)), round(float(N(sB[1])), 2) == 4.65, round(float(N(sB[0])), 2) == -0.65)
# Example C
print(sols(Eq(2*x**2 + 8*x - 10, 0)) == [-5, 1], sols(Eq(3*x**2 - 12*x + 15, 0)) == [], vertex(3*x**2 - 12*x + 15) == (2, 3))
# Example D
print(expand((x + 4)**2 - 13) == x**2 + 8*x + 3, vertex(x**2 + 8*x + 3) == (-4, -13))
print(expand(2*(x - 3)**2 - 11) == 2*x**2 - 12*x + 7, vertex(2*x**2 - 12*x + 7) == (3, -11))
# gold box
print(sols(Eq(x**2 + 14*x, 15)) == [-15, 1])

# Practice
print(expand((x + 8)**2) == x**2 + 16*x + 64, expand((x - Rational(3, 2))**2) == x**2 - 3*x + Rational(9, 4))  # (a)
print(sols(Eq(x**2 + 10*x, 24)) == [-12, 2])                                                              # (b)
sc = sols(Eq(x**2 - 6*x + 1, 0))
print(same(sc[1], 3 + 2*sqrt(2)), same(sc[0], 3 - 2*sqrt(2)))                                             # (c)
print(sols(Eq(2*x**2 - 4*x - 16, 0)) == [-2, 4])                                                           # (d)
se = sols(Eq(4*x**2 + 8*x - 1, 0))
print(same(se[1], -1 + sqrt(5)/2), same(se[0], -1 - sqrt(5)/2), round(float(N(se[1])), 2) == 0.12, round(float(N(se[0])), 2) == -2.12)  # (e)
print(sols(Eq(x**2 + 2*x + 6, 0)) == [])                                                                   # (f)
print(expand((x - 5)**2 - 7) == x**2 - 10*x + 18, vertex(x**2 - 10*x + 18) == (5, -7))                    # (g)(i)
print(expand(3*(x + 1)**2 - 5) == 3*x**2 + 6*x - 2, vertex(3*x**2 + 6*x - 2) == (-1, -5))                 # (g)(ii)
print(sols(Eq(w*(w + 2), 120), w) == [-12, 10], 10 * 12 == 120)                                           # (h)
