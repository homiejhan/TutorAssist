from sympy import *
x = symbols('x', real=True)
def anti(F, f, pts=(Rational(1, 3), 2, 5, Rational(-1, 2))):
    d = diff(F, x) - f
    return simplify(d) == 0 or all(abs(N(d.subs(x, p))) < 1e-12 for p in pts if f.subs(x, p).is_finite)
def same(a, b): return simplify(a - b) == 0 or abs(N(a - b, 30)) < 1e-20
# Example A
q, r = div(x**2 + 3*x - 1, x + 1, x)
print(q == x + 2 and r == -3, anti(x**2/2 + 2*x - 3*log(Abs(x + 1)), (x**2 + 3*x - 1)/(x + 1)))
# Example B
q, r = div(x**3 + 2*x**2 + x + 5, x**2 + 1, x)
print(q == x + 2 and r == 3, anti(x**2/2 + 2*x + 3*atan(x), (x**3 + 2*x**2 + x + 5)/(x**2 + 1)))
# Example C
print(6**2 - 4*13 == -16, expand((x + 3)**2 + 4) == x**2 + 6*x + 13, anti(atan((x + 3)/2)/2, 1/(x**2 + 6*x + 13)))
# Example D
v = integrate((2*x + 5)/(x**2 + 2*x + 5), (x, -1, 1))
print(same(v, log(2) + 3*pi/8), abs(float(log(2) + 3*pi/8) - 1.871) < 5e-4)
print(anti(log(x**2 + 2*x + 5) + Rational(3, 2)*atan((x + 1)/2), (2*x + 5)/(x**2 + 2*x + 5)))
# Practice
print(anti(x**2/2 + 2*x - 3*log(Abs(x + 2)), (x**2 + 4*x + 1)/(x + 2)))
print(anti(2*x + 5*log(Abs(x - 3)), (2*x - 1)/(x - 3)))
print(anti(atan(x/4)/4, 1/(x**2 + 16)))
print(anti(atan((x - 2)/2)/2, 1/(x**2 - 4*x + 8)))
print(anti(x**2/2 + 2*atan(x), (x**3 + x + 2)/(x**2 + 1)))
print(anti(log(x**2 + 4*x + 5)/2 + 2*atan(x + 2), (x + 4)/(x**2 + 4*x + 5)))
g = integrate(x**2/(x**2 + 1), (x, 0, 1))
print(same(g, 1 - pi/4), abs(float(1 - pi/4) - 0.215) < 5e-4)
h = integrate(1/(x**2 - 2*x + 5), (x, 1, 3))
print(same(h, pi/8), abs(float(pi/8) - 0.393) < 5e-4)
