from sympy import *
x = symbols('x', positive=True)
xr = symbols('xr', real=True)
def anti(F, f, var=x, pts=(Rational(1, 3), Rational(7, 5), 2, Rational(5, 2))):
    d = diff(F, var) - f
    return simplify(d) == 0 or all(abs(N(d.subs(var, p))) < 1e-12 for p in pts)
# Example A
print(anti((4 + x**3)**6 / 18, x**2 * (4 + x**3)**5))
# Example B
print(anti(-exp(-4*x)/4, exp(-4*x)), anti(tan(3*x + 1)/3, sec(3*x + 1)**2))
# Example C
print(anti(log(x**2 + 3*x + 5), (2*x + 3)/(x**2 + 3*x + 5)))
print(all(x2**2 + 3*x2 + 5 > 0 for x2 in [-10, -1.5, 0, 3]) and (3**2 - 4*5) < 0)   # always positive
print(anti(-log(Abs(cos(xr))), tan(xr), xr, pts=(Rational(1, 3), 2, Rational(-7, 5))))
print(all(abs(N(-log(Abs(cos(v))) - log(Abs(sec(v))))) < 1e-12 for v in [0.5, 2, -1.2, 4]))
# Example D
print(anti(Rational(2, 5)*(x - 1)**Rational(5, 2) + Rational(2, 3)*(x - 1)**Rational(3, 2), x*sqrt(x - 1), pts=(Rational(3, 2), 2, 5)))
# common-mistake bullet: 2/5 x^(5/2) etc. not needed; check (x^2+1)^3 expands
# Practice
print(anti(Rational(3, 5)*(x**2 - 7)**5, 6*x*(x**2 - 7)**4))
print(anti(Rational(2, 3)*sqrt(x**3 + 2), x**2/sqrt(x**3 + 2)))
print(anti(-cos(4*x)/4 + 2*exp(x/2), sin(4*x) + exp(x/2)))
print(anti(exp(sin(x)), exp(sin(x))*cos(x)))
print(anti(log(Abs(xr**3 + 1))/3, xr**2/(xr**3 + 1), xr, pts=(Rational(1, 3), 2, Rational(-3, 2))))
print(anti(atan(x**2)/2, x/(1 + x**4)))
print(anti(log(x)**3/3, log(x)**2/x))
print(anti(Rational(2, 5)*(x + 3)**Rational(5, 2) - 2*(x + 3)**Rational(3, 2), x*sqrt(x + 3)))
