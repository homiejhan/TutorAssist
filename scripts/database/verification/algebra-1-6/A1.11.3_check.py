"""A1.11.3 Graphing Quadratic Functions — recompute axis, vertex, intercept, plotted points and zeros."""
from sympy import symbols, Rational, Poly, solve

x = symbols('x')

def axis(f):
    a, b, c = Poly(f, x).all_coeffs()
    return Rational(-b, 2 * a)

def vertex(f):
    h = axis(f)
    return (h, f.subs(x, h))

def on(f, pts):
    return all(f.subs(x, px) == py for px, py in pts)

def reflect(f, pts):
    h = axis(f)
    return all(f.subs(x, 2*h - px) == py for px, py in pts)

# Key idea: y-intercepts
print((x**2 - 2).subs(x, 0) == -2, (-2*x**2 - 6*x - 3).subs(x, 0) == -3)
# Example A
fA = x**2 - 6*x + 5
print(vertex(fA) == (3, -4), fA.subs(x, 0) == 5, on(fA, [(1, 0), (2, -3), (6, 5), (5, 0), (4, -3)]))
# Example B: y + 4x = -2x^2 + 1
fB = -2*x**2 + 1 - 4*x
print(vertex(fB) == (-1, 3), fB.subs(x, 0) == 1, on(fB, [(1, -5), (-2, 1), (-3, -5)]))
# Example C
fC = -16*x**2 + 48*x
print(vertex(fC) == (Rational(3, 2), 36), on(fC, [(1, 32), (2, 32), (3, 0), (0, 0)]), sorted(solve(fC, x)) == [0, 3])
# gold box: (0,-5) reflected across x=2 -> (4,-5)
print(2*2 - 0 == 4)

# Practice
fa = x**2 + 2*x - 3
print(vertex(fa) == (-1, -4), fa.subs(x, 0) == -3, on(fa, [(1, 0), (-2, -3), (-3, 0)]))        # (a)
fb = -x**2 + 4*x
print(vertex(fb) == (2, 4), fb.subs(x, 0) == 0, on(fb, [(1, 3), (4, 0), (3, 3)]))             # (b)
fc = 2*x**2 - 8*x + 5
print(vertex(fc) == (2, -3), fc.subs(x, 0) == 5, on(fc, [(1, -1), (4, 5), (3, -1)]))          # (c)
fd = 2*x**2 + 4*x - 1   # from y - 2x^2 = 4x - 1
print(vertex(fd) == (-1, -3), fd.subs(x, 0) == -1, on(fd, [(1, 5), (-2, -1), (-3, 5)]))       # (d)
# (e) axis x=-2 through (1,6),(-2,-3): vertex (-2,-3); reflection of (1,6) is (-5,6); opens upward since 6 > -3
print(2*(-2) - 1 == -5, 6 > -3)
ff = -16*x**2 + 80*x
print(vertex(ff) == (Rational(5, 2), 100), sorted(solve(ff, x)) == [0, 5])                      # (f)
