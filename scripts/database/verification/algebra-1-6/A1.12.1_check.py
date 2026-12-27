"""A1.12.1 Solving Quadratic Equations by Graphing — zeros, vertices and plotted points recomputed."""
from sympy import symbols, Rational, solve, Poly, Eq

x = symbols('x', real=True)

def vertex(f):
    a, b, c = Poly(f, x).all_coeffs()
    h = Rational(-b, 2 * a)
    return (h, f.subs(x, h))

def zeros(f):
    return sorted(solve(f, x))

def on(f, pts):
    return all(f.subs(x, px) == py for px, py in pts)

# Example A
fA = x**2 - 2*x - 8
print(zeros(fA) == [-2, 4], vertex(fA) == (1, -9), on(fA, [(0, -8), (-1, -5), (2, -8), (3, -5)]))
# Example B
fB1 = x**2 + 6*x + 9
print(zeros(fB1) == [-3], vertex(fB1) == (-3, 0), on(fB1, [(-2, 1), (-4, 1)]))
fB2 = x**2 - 2*x + 3   # x^2 + 3 = 2x
print(zeros(fB2) == [], vertex(fB2) == (1, 2), [fB2.subs(x, v) for v in range(-1, 4)] == [6, 3, 2, 3, 6])
# Example C
fC = -16*x**2 + 24*x
print(zeros(fC) == [0, Rational(3, 2)], vertex(fC) == (Rational(3, 4), 9), on(fC, [(Rational(1, 2), 8), (1, 8)]))
# gold box: x^2 + 5 = 4x has no real solutions
print(zeros(x**2 - 4*x + 5) == [])

# Practice
fa = x**2 - 9
print(zeros(fa) == [-3, 3], vertex(fa) == (0, -9), on(fa, [(1, -8), (2, -5)]))               # (a)
fb = x**2 - 4*x + 4
print(zeros(fb) == [2], vertex(fb) == (2, 0), on(fb, [(1, 1), (3, 1)]))                      # (b)
fc = -x**2 + 2*x + 3
print(zeros(fc) == [-1, 3], vertex(fc) == (1, 4), on(fc, [(2, 3)]))                          # (c)
fd = x**2 + 2*x + 5
print(zeros(fd) == [], vertex(fd) == (-1, 4), on(fd, [(-2, 5)]))                             # (d)
fe = x**2 - 6*x + 8   # x^2 = 6x - 8
print(zeros(fe) == [2, 4], vertex(fe) == (3, -1), solve(Eq(x**2, 6*x - 8), x) == [2, 4])    # (e)
# (f) conceptual — checked against Holt-A1 §8-5 p. 554 ("two, one, or no zeros") : (i) always (ii) sometimes (iii) never
print(zeros(-(x - 1)**2 + 4) == [-1, 3], zeros(-(x - 1)**2 - 4) == [], len(zeros((x - 1)**2 - 4)) == 2)
fg = -16*x**2 + 40*x
print(zeros(fg) == [0, Rational(5, 2)], vertex(fg) == (Rational(5, 4), 25))                    # (g)
