"""A1.11.2 Characteristics of Quadratic Functions — zeros, axis, vertex recomputed from each function."""
from sympy import symbols, Rational, solve, Poly

x = symbols('x')

def axis(f):
    a, b, c = Poly(f, x).all_coeffs()
    return Rational(-b, 2 * a)

def vertex(f):
    h = axis(f)
    return (h, f.subs(x, h))

def zeros(f):
    return sorted(solve(f, x))

# Example A
fA = x**2 - 2*x - 3
print(zeros(fA) == [-1, 3])
# Example B
print(axis(fA) == 1, axis(2*x**2 + 8*x - 1) == -2, (2*x**2 + 8*x - 1).subs(x, -3) == (2*x**2 + 8*x - 1).subs(x, -1) == -7)
# Example C
fC = -x**2 + 6*x - 5
print(vertex(fC) == (3, 4), fC.subs(x, 2) == fC.subs(x, 4) == 3, Poly(fC, x).all_coeffs()[0] < 0)
# Example D
fD = Rational(-5, 100)*x**2 + 2*x + 3
print(vertex(fD) == (20, 23), fD.subs(x, 10) == fD.subs(x, 30) == 18)
# gold box
print(axis(5*x**2 - 10*x + 3) == 1, -(-1)**2 == -1)

# Practice
fa = x**2 - 4*x + 3
print(zeros(fa) == [1, 3])                                       # (a)
print(axis(fa) == 2, vertex(fa) == (2, -1))                      # (b)
print(axis(x**2 + 6*x - 2) == -3)                                # (c)(i)
print(axis(-2*x**2 + 5*x + 1) == Rational(5, 4))                 # (c)(ii)
fe = x**2 - 8*x + 10
print(vertex(fe) == (4, -6), fe.subs(x, 3) == fe.subs(x, 5) == -5)  # (d)(i)
ff = -3*x**2 - 12*x + 1
print(vertex(ff) == (-2, 13), ff.subs(x, -1) == 10)              # (d)(ii)
fg = x**2 + 4*x - 5
print(zeros(fg) == [-5, 1], Rational(-5 + 1, 2) == -2, vertex(fg) == (-2, -9))  # (e)
fh = Rational(-2, 100)*x**2 + Rational(16, 10)*x
print(vertex(fh) == (40, 32), fh.subs(x, 30) == fh.subs(x, 50) == 30)  # (f)
