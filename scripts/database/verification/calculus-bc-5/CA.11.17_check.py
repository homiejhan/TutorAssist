from sympy import *
from scipy.integrate import quad
import numpy as np, math
x, b = symbols('x b', positive=True)
def holds(expr, a, B=200, n=4000, strict=False):  # numeric check of expr >= 0 on [a, B]
    xs = np.linspace(a, B, n)
    f = lambdify(x, expr, 'numpy')
    v = f(xs)
    return bool(np.all(v > 0) if strict else np.all(v >= -1e-15))
# p-integrals
print('p', integrate(x**-2, (x, 1, oo)) == 1, integrate(x**-1, (x, 1, oo)) == oo, integrate(x**Rational(-1, 2), (x, 0, 1)) == 2, integrate(x**-2, (x, 0, 1)) == oo)
# A
vA = quad(lambda t: 1/(t**3 + 2), 1, np.inf)[0]
print('A', holds(1/x**3 - 1/(x**3 + 2), 1, strict=True), integrate(x**-3, (x, 1, oo)) == Rational(1, 2), round(vA, 2) == 0.31, vA)
# B
print('B', holds((1 + cos(x)**2)/sqrt(x) - 1/sqrt(x), 1), limit(2*sqrt(b) - 2, b, oo) == oo)
# C
print('C', holds(1/(x + 1) - 1/(2*x), 1), integrate(1/(2*x), (x, 1, oo)) == oo, integrate(1/(x + 1), (x, 1, oo)) == oo)
# D
vD = quad(lambda t: math.exp(t)/math.sqrt(t), 0, 1)[0]
print('D', holds(E/sqrt(x) - exp(x)/sqrt(x), 1e-6, 1), integrate(E/sqrt(x), (x, 0, 1)) == 2*E, round(float(2*E), 2) == 5.44, round(vD, 2) == 2.93, 2 < vD < 5.44, vD)
# mistake bullet: 1/(x-1) <= 2/x iff x >= 2 (x>1)
print('mist', solve_univariate_inequality(1/(x - 1) <= 2/x, x, relational=False).intersect(Interval.open(1, oo)) == Interval(2, oo))
# a
print('a', holds(1/x**4 - 1/(x**4 + x + 1), 1, strict=True), integrate(x**-4, (x, 1, oo)) == Rational(1, 3))
# b
print('b', holds(1/(sqrt(x) - 1) - 1/sqrt(x), 4, strict=True), limit(2*sqrt(b) - 4, b, oo) == oo)
# c
print('c', holds(1/x**2 - sin(x)**2/x**2, 1), integrate(x**-2, (x, 1, oo)) == 1)
# d
print('d', math.log(3) > 1, holds(log(x)/x - 1/x, 3, strict=True), integrate(1/x, (x, 3, oo)) == oo)
# e
print('e', holds(1/x**2 - x/(x**3 + 1), 1, strict=True))
# f
print('f', holds(1/sqrt(x) - 1/(sqrt(x) + x**2), 1e-6, 1, strict=True))
# g
print('g', holds(1/(sqrt(x) + 3) - 1/(2*sqrt(x)), 9), integrate(1/(2*sqrt(x)), (x, 9, oo)) == oo, integrate(1/(sqrt(x) + 3), (x, 1, oo)) == oo)
# h
vh = quad(lambda t: 1/(t**4 + 1), 2, np.inf)[0]
print('h', integrate(x**-4, (x, 2, oo)) == Rational(1, 24), 0 < vh < 1/24, round(vh, 4) == 0.0406, round(1/24, 4) == 0.0417, vh)
