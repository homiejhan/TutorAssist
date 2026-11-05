from sympy import *
x = symbols('x', real=True)
I = lambda f, a, b: integrate(f, (x, a, b))
# gold box example
F = x**3 - 2*x**2
print(F.subs(x, 2) - F.subs(x, -1) == 3)
# Example A
print(I(3*sqrt(x) - 2/x**2, 1, 4) == Rational(25, 2))
# Example B
print(simplify(I(sec(x)**2 + sin(x), 0, pi/3) - (sqrt(3) + Rational(1, 2))) == 0, abs(float(sqrt(3) + 0.5) - 2.232) < 5e-4)
print(I(4/(1 + x**2), 0, 1) == pi)
# Example C
t = symbols('t', positive=True)
net = integrate(20 + 6*sqrt(t), (t, 0, 9))
print(net == 288, 100 + net == 388, 20 + 6*sqrt(9) == 38)
# Example D
f = x**2 - 4*x + 3
print(solve(f, x) == [1, 3], I(f, 0, 1) == Rational(4, 3), I(f, 1, 3) == -Rational(4, 3), I(f, 3, 4) == Rational(4, 3))
print(I(f, 0, 4) == Rational(4, 3), I(Abs(f), 0, 4) == 4)
# mistake bullet
print(I(sin(x), 0, pi) == 2)
# Practice
print(I(3*x**2 - 4*x + 1, -1, 2) == 6)
print(I(x**Rational(1, 3), 1, 8) == Rational(45, 4))
print(I(cos(x) + 2*sin(x), 0, pi/2) == 3)
print(I(3/x, 1, exp(2)) == 6)
print(I(1/sqrt(1 - x**2), 0, Rational(1, 2)) == pi/6)
print(I((x**2 + 1)/x**2, 1, 2) == Rational(3, 2))
g = integrate(600 + 90*sqrt(t), (t, 0, 4))
print(g == 2880, 48000 + g == 50880)
h = x**3 - x
print(I(h, -1, 0) == Rational(1, 4), I(h, 0, 1) == -Rational(1, 4), I(h, 1, 2) == Rational(9, 4))
print(I(h, -1, 2) == Rational(9, 4), I(Abs(h), -1, 2) == Rational(11, 4))
