from sympy import *
from mpmath import quad, sqrt as msq, exp as mexp, cos as mcos, pi as mpi, e as me
x, y = symbols('x y', positive=True)
def arclen_exact(f, a, b, var=x):
    return integrate(sqrt(1 + diff(f, var)**2), (var, a, b))
def num(f, a, b, var=x):
    g = lambdify(var, sqrt(1 + diff(f, var)**2), 'mpmath')
    return quad(g, [a, b])
# chords picture
ch = sqrt(Rational(5,4)) + sqrt(Rational(13,4)) + sqrt(Rational(29,4))
print(abs(float(ch) - 5.61) < 0.005, abs(float(num(x**2/2, 0, 3)) - 5.65) < 0.005)
# Example A
fA = Rational(2,3)*(x - 1)**Rational(3,2)
print(simplify(1 + diff(fA, x)**2 - x) == 0, abs(float(num(fA, 1, 4)) - 14/3) < 1e-9, abs(sqrt(9 + fA.subs(x, 4)**2) - sqrt(21)) < 1e-12)
# Example B
fB = x**4/8 + 1/(4*x**2)
print(simplify(1 + diff(fB, x)**2 - (x**3/2 + 1/(2*x**3))**2) == 0, abs(float(num(fB, 1, 2)) - 33/16) < 1e-9)
# Example C
print(abs(float(num(exp(x), 0, 1)) - 2.003) < 5e-4, abs(float(msq(1 + (me - 1)**2)) - 1.988) < 5e-4)
# Example D (x = y^2/2)
LD = num(y**2/2, 0, 2, y)
print(abs(float(LD) - 2.958) < 5e-4, float(LD) > 2*2**0.5,
      abs(float(LD) - float(num(sqrt(2*x), 1e-12, 2))) < 1e-4)   # same length computed in x (improper)
# Practice
print(abs(float(num(sin(x), 0, float(pi))) - 3.820) < 5e-4)                                   # a
print(simplify(arclen_exact(3*x + 2, 0, 4) - 4*sqrt(10)) == 0, sqrt(16 + 144) == 4*sqrt(10))   # b
print(abs(float(num(x**Rational(3,2)/3, 0, 12)) - 56/3) < 1e-9)                        # c
fd = x**3/3 + 1/(4*x)
print(simplify(1 + diff(fd, x)**2 - (x**2 + 1/(4*x**2))**2) == 0, abs(float(num(fd, 1, 2)) - 59/24) < 1e-9)  # d
Le = num(y**Rational(3,2), 0, 4, y)
print(abs(float(Le) - float(Rational(8,27)*(10*sqrt(10) - 1))) < 1e-9, abs(float(Le) - 9.073) < 5e-4,
      abs(float(Le) - float(num(x**Rational(2,3), 1e-14, 8))) < 1e-4)                  # e
print(abs(float(num(Rational(2,100)*x**2, -10, 10, x) if False else quad(lambda t: msq(1 + (0.04*t)**2), [-10, 10])) - 20.521) < 5e-4)  # f
for g in (2*x**3 + 1, -2*x**3 + 1):
    print(simplify(1 + diff(g, x)**2 - (1 + 36*x**4)) == 0 and g.subs(x, 0) == 1)        # g
