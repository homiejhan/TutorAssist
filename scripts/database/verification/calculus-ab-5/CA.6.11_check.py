from sympy import *
x = symbols('x', real=True)
I = lambda f, a, b: integrate(f, (x, a, b))
def same(a, b): return simplify(a - b) == 0 or abs(N(a - b, 30)) < 1e-20
# Example A
print(same(I(x*sqrt(x**2 + 16), 0, 3), Rational(61, 3)), abs(61/3 - 20.3) < 0.05)
# Example B
print(same(I(cos(x)/sin(x)**2, pi/6, pi/2), 1))
# Example C
v = I(x/(x**2 - 9), 0, 2)
print(same(v, log(Rational(5, 9))/2), abs(float(log(Rational(5, 9))/2) + 0.294) < 5e-4)
# Example D
v = I(x*exp(-x**2), 0, 1)
print(same(v, (1 - exp(-1))/2), abs(float((1 - exp(-1))/2) - 0.316) < 5e-4)
xm = solve(diff(x*exp(-x**2), x), x)
ymax = max(float(x0*exp(-x0**2)) for x0 in xm)
print(abs(ymax - 0.43) < 0.005, float(v) < ymax)
# Practice
print(same(I(sqrt(2*x - 1), 1, 5), Rational(26, 3)))
print(same(I(x**2*(x**3 + 1)**4, 0, 1), Rational(31, 15)))
print(same(I(sin(x)*cos(x)**2, 0, pi/3), Rational(7, 24)))
print(same(I((1 + log(x))**2/x, 1, E), Rational(7, 3)))
print(same(I(x/(1 + x**4), 0, 1), pi/8))
print(same(I(exp(x)/(1 + exp(x)), 0, log(2)), log(Rational(3, 2))), abs(float(log(1.5)) - 0.405) < 5e-4)
print(same(I(x/sqrt(x**2 + 9), 0, 4), 2))
t = symbols('t', real=True)
amt = integrate(40*t*exp(-t**2/2), (t, 0, 2))
print(same(amt, 40*(1 - exp(-2))), abs(float(amt) - 34.6) < 0.05)
