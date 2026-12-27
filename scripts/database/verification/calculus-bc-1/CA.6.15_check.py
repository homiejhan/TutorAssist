from sympy import *
x, t, b = symbols('x t b', positive=True)
xr = symbols('xr', real=True)
# Example A
print(integrate(6/x**3, (x, 1, oo)) == 3, integrate(1/sqrt(x), (x, 1, oo)) == oo)
print(limit(3 - 3/b**2, b, oo) == 3)
# Example B
FB = integrate(x*exp(-x/3), (x, 0, b))
print(simplify(FB - (-3*b*exp(-b/3) - 9*exp(-b/3) + 9)) == 0, limit(FB, b, oo) == 9)
print(abs(float(integrate(x*exp(-x/3), (x, 0, 60))) - 8.99996) < 1e-4)
# Example C
print(integrate(1/sqrt(4 - x), (x, 0, 4)) == 4)
# Example D: left piece diverges; naive FTC gives -3/2
c = symbols('c')
left = limit(-1/(c - 1) - 1, c, 1, '-')
naive = (-1/(xr - 1)).subs(xr, 3) - (-1/(xr - 1)).subs(xr, 0)
print(left == oo, naive == Rational(-3, 2))
# Practice
print(integrate(5/x**2, (x, 2, oo)) == Rational(5, 2))                     # a
print(integrate(6*exp(-3*x), (x, 0, oo)) == 2)                             # b
print(limit(log(b - 2) - log(1), b, oo) == oo)                              # c
print(integrate(1/sqrt(x), (x, 0, 9)) == 6)                                 # d
# e: x^(-1/3) real cube root; left piece integral of -(-x)^(-1/3) on [-1,0]
left_e = integrate(-(x)**Rational(-1, 3), (x, 0, 1))   # substitution x -> -x: int_{-1}^0 cbrt(x)^-1 dx = -int_0^1 x^(-1/3) dx
right_e = integrate(x**Rational(-1, 3), (x, 0, 8))
print(left_e == Rational(-3, 2), right_e == 6, left_e + right_e == Rational(9, 2))   # e
print(integrate(log(x)/x**2, (x, 1, oo)) == 1)                              # f
vg = integrate(4/(x**2 - 1), (x, 2, oo))
print(simplify(vg - 2*log(3)) == 0, abs(float(vg) - 2.197) < 1e-3)          # g
print(integrate(120*exp(-Rational(5, 100)*t), (t, 0, oo)) == 2400)          # h
# symmetric-limit trap in Common mistakes
print(integrate(xr, (xr, -b, b)) == 0, integrate(x, (x, 0, oo)) == oo)
