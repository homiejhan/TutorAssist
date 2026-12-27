from sympy import *
x, y, s = symbols('x y s', positive=True)
EQ = sqrt(3)/4; LEG = Rational(1, 2); HYP = Rational(1, 4); SEMI = pi/8
# formula derivations (checked against Stewart §6.2 Ex. 7 and Demana §8.3 Quick Review)
print(simplify(Rational(1, 2)*s*(sqrt(3)/2*s) - EQ*s**2) == 0,
      simplify(Rational(1, 2)*(s/sqrt(2))**2 - HYP*s**2) == 0,
      simplify(Rational(1, 2)*pi*(s/2)**2 - SEMI*s**2) == 0)
# Example A
VA = integrate(SEMI*(sqrt(x))**2, (x, 0, 9))
print(simplify(VA - 81*pi/16) == 0, simplify(9*(9*pi/8)/2 - VA) == 0)
# Example B
VB = integrate(EQ*(4 - x**2)**2, (x, -2, 2))
print(simplify(VB - 128*sqrt(3)/15) == 0, integrate((4 - x**2)**2, (x, -2, 2)) == Rational(512, 15))
# Example C
xx = symbols('xx', real=True)
sC = 2*sqrt(4 - xx**2)
print(integrate(LEG*sC**2, (xx, -2, 2)) == Rational(64, 3), integrate(HYP*sC**2, (xx, -2, 2)) == Rational(32, 3))
# Example D
yy = symbols('yy', real=True)
print(simplify(integrate(SEMI*(4 - yy**2)**2, (yy, -2, 2)) - 64*pi/15) == 0)
# Practice
print(simplify(integrate(EQ*(2 - xx)**2, (xx, 0, 2)) - 2*sqrt(3)/3) == 0)            # a
print(simplify(integrate(SEMI*(2*xx - xx**2)**2, (xx, 0, 2)) - 2*pi/15) == 0)         # b
print(integrate(LEG*(4 - xx)**2, (xx, 0, 4)) == Rational(32, 3))                      # c
print(integrate(HYP*(sqrt(x))**2, (x, 0, 4)) == 2)                                    # d
print(simplify(integrate(EQ*(2*sqrt(9 - xx**2))**2, (xx, -3, 3)) - 36*sqrt(3)) == 0)  # e
print(simplify(integrate(SEMI*(2*sqrt(y))**2, (y, 0, 4)) - 4*pi) == 0)                # f
print(simplify(integrate(EQ*(2*yy - yy**2)**2, (yy, 0, 2)) - 4*sqrt(3)/15) == 0)      # g
print(simplify(SEMI*s**2/s**2 - pi/8) == 0)                                           # h
