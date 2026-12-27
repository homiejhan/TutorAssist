from sympy import *
x, y = symbols('x y', real=True)
disc = lambda R, v, a, b: pi*integrate(R**2, (v, a, b))
# Example A
print(simplify(disc(x**2, x, 0, 2) - 32*pi/5) == 0, simplify(pi*16*2/5 - disc(x**2, x, 0, 2)) == 0)
# Example B: R(y) = sqrt(y)
print(simplify(disc(sqrt(y), y, 0, 4) - 8*pi) == 0, simplify(pi*2**2*4/2 - 8*pi) == 0)
# Example C
print(simplify(disc(x/2, x, 0, 6) - 18*pi) == 0, simplify(Rational(1, 3)*pi*9*6 - 18*pi) == 0)
# Practice
print(simplify(disc(sqrt(x), x, 0, 9) - 81*pi/2) == 0)                           # a
print(simplify(disc(x**3, x, 0, 1) - pi/7) == 0)                                 # b
print(simplify(disc(sec(x), x, 0, pi/4) - pi) == 0)                              # c
print(simplify(disc(exp(-x), x, 0, 1) - pi/2*(1 - exp(-2))) == 0, round(float(pi/2*(1 - exp(-2))), 3) == 1.358)  # d
print(simplify(disc(sqrt(y/2), y, 0, 8) - 16*pi) == 0)                           # e
print(simplify(disc(4 - y**2, y, -2, 2) - 512*pi/15) == 0)                       # f
print(simplify(disc(sqrt(25 - x**2), x, 0, 5) - 250*pi/3) == 0, simplify(Rational(2, 3)*pi*125 - 250*pi/3) == 0)  # g
print(simplify(disc(sqrt(4*y), y, 0, 4) - 32*pi) == 0, round(float(32*pi), 1) == 100.5)  # h
