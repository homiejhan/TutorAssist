from sympy import *
x, y = symbols('x y', real=True)
disc = lambda R, v, a, b: pi*integrate(expand(R**2), (v, a, b))
# Example A
print(simplify(disc(4 - x**2, x, -2, 2) - 512*pi/15) == 0)
# Example B: about x = 4, x = y^2, 0<=y<=2
print(simplify(disc(4 - y**2, y, 0, 2) - 256*pi/15) == 0)
# Example C
VC = disc(exp(x) - 1, x, 0, 1)
print(simplify(VC - pi*(exp(2)/2 - 2*E + Rational(5, 2))) == 0, round(float(VC), 2) == 2.38, float(pi*(E - 1)**2) > float(VC))
# Practice
print(simplify(disc(9 - x**2, x, -3, 3) - 1296*pi/5) == 0)                        # a
print(simplify(disc(3 - sqrt(x), x, 0, 9) - 27*pi/2) == 0)                        # b
print(simplify(disc((x**2 + 1) - 1, x, 0, 2) - 32*pi/5) == 0)                     # c
print(simplify(disc(2 - sqrt(y), y, 0, 4) - 8*pi/3) == 0)                         # d
print(sorted(solve(Eq(3 - y**2, -1), y)) == [-2, 2], simplify(disc((3 - y**2) + 1, y, -2, 2) - 512*pi/15) == 0)  # e
print(simplify(disc(4 - (4 - x), x, 0, 4) - 64*pi/3) == 0, simplify(Rational(1, 3)*pi*16*4 - 64*pi/3) == 0)    # f
Vg = disc(E - exp(y), y, 0, 1)
print(simplify(Vg - pi*(2*E - exp(2)/2 - Rational(1, 2))) == 0, round(float(Vg), 3) == 3.902)  # g
print(simplify(disc(9 - y**2, y, 0, 3) - 648*pi/5) == 0, simplify(disc(9 - sqrt(x), x, 0, 9) - 648*pi/5) != 0)  # h
