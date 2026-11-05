from sympy import *
x = symbols('x', positive=True)
def isanti(F, f, pts=(3.3, 4.1, 5.7)):
    d = diff(F, x) - f
    return all(abs(N(d.subs(x, p))) < 1e-12 for p in pts)
# A (0<x<5)
print('A', isanti(-sqrt(25 - x**2)/(25*x), 1/(x**2*sqrt(25 - x**2)), (0.7, 2.2, 4.1)))
# B
IB = integrate((x**2 + 4)**Rational(-3, 2), (x, 0, 2))
F = x/(4*sqrt(x**2 + 4))
print('B', simplify(IB - sqrt(2)/8) == 0, simplify(F.subs(x, 2) - F.subs(x, 0) - sqrt(2)/8) == 0, isanti(F, (x**2 + 4)**Rational(-3, 2)))
# C (x>3)
print('C', isanti(sqrt(x**2 - 9) - 3*asec(x/3), sqrt(x**2 - 9)/x))
# D
print('D', isanti(log(sqrt(x**2 + 6*x + 13) + x + 3), 1/sqrt(x**2 + 6*x + 13), (0.3, 1.7, 4.0)))
# a
Ia = integrate(sqrt(9 - x**2), (x, 0, 3))
print('a', simplify(Ia - 9*pi/4) == 0)
# b (0<x<2)
print('b', isanti(2*asin(x/2) - x*sqrt(4 - x**2)/2, x**2/sqrt(4 - x**2), (0.3, 1.1, 1.9)))
# c
print('c', isanti(-sqrt(x**2 + 9)/(9*x), 1/(x**2*sqrt(x**2 + 9))))
# d
Id = Integral(1/(x**2*sqrt(x**2 - 4)), (x, 2*sqrt(2), 4)).evalf(20)
print('d', abs(Id - N((sqrt(3) - sqrt(2))/8, 20)) < 1e-15, round(float((sqrt(3) - sqrt(2))/8), 4) == 0.0397)
# e
print('e', isanti(sqrt(x**2 + 16), x/sqrt(x**2 + 16)), isanti(log(x + sqrt(x**2 + 16)), 1/sqrt(x**2 + 16)),
      simplify(log((sqrt(x**2 + 16) + x)/4) - log(x + sqrt(x**2 + 16)) + log(4)) == 0)
# f
print('f', isanti((x - 1)/(4*sqrt(x**2 - 2*x + 5)), (x**2 - 2*x + 5)**Rational(-3, 2), (0.2, 1.3, 3.9)))
# g
L = Integral(sqrt(1 + x**2), (x, 0, 1)).evalf(20)
Lc = (sqrt(2) + log(1 + sqrt(2)))/2
print('g', abs(L - N(Lc, 20)) < 1e-15, round(float(Lc), 3) == 1.148)
