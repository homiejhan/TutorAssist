from sympy import *
x = symbols('x', real=True)
xp = symbols('xp', positive=True)
def anti(F, f, var=x, pts=(Rational(1, 3), 2, 5, Rational(7, 2))):
    d = diff(F, var) - f
    return simplify(d) == 0 or all(abs(N(d.subs(var, p))) < 1e-12 for p in pts)
# Example A
print(anti(Rational(2, 5)*xp**Rational(5, 2) + Rational(4, 3)*xp**Rational(3, 2) + 2*sqrt(xp), (xp + 1)**2/sqrt(xp), xp))
# Example B
print(anti(log(x**2 + 9)/2, x/(x**2 + 9)), anti(atan(x/3)/3, 1/(x**2 + 9)), anti(x - 3*atan(x/3), x**2/(x**2 + 9)))
# Example C
print(anti(tan(x) - x, tan(x)**2, pts=(Rational(1, 3), 1, Rational(-1, 2))))
# Example D
print(anti(log(Abs(x**2 - 1))/2, x/(x**2 - 1)))
print(apart(1/(x**2 - 1), x) == Rational(1, 2)/(x - 1) - Rational(1, 2)/(x + 1))
print(anti(log(Abs((x - 1)/(x + 1)))/2, 1/(x**2 - 1)), anti(x*exp(x) - exp(x), x*exp(x)))
# Practice
print(anti(Rational(3, 2)*x**2 - 2*log(Abs(x)), (3*x**2 - 2)/x))
print(anti(exp(x**3)/3, x**2*exp(x**3)))
print(anti(log(x**2 + 4*x + 7)/2, (x + 2)/(x**2 + 4*x + 7)), 4**2 - 4*7 < 0)
print(anti(atan((x + 2)/sqrt(3))/sqrt(3), 1/(x**2 + 4*x + 7)))
q, r = div(x**2 + 2, x + 1, x)
print(q == x - 1 and r == 3, anti(x**2/2 - x + 3*log(Abs(x + 1)), (x**2 + 2)/(x + 1)))
print(anti(2*sin(sqrt(xp)), cos(sqrt(xp))/sqrt(xp), xp))
print(anti(asin(x/3), 1/sqrt(9 - x**2), pts=(Rational(1, 3), 2, Rational(-5, 2), 1)))
# (h): classification claims checked against Stewart-ET §7.5 step 3; algebra for (iii) and (iv):
q, r = div(x**3 + 1, x**2 + 1, x)
print(q == x and r == 1 - x)                                   # (iv) x - (x - 1)/(x^2 + 1)
print(degree(x + 5, x) < degree(expand((x - 1)*(x + 2)), x))   # (iii) proper, distinct linear factors
print(simplify(diff(sin(x**2)/2, x) - x*cos(x**2)) == 0)       # (ii) substitution works
print(integrate(x*cos(x), x) == x*sin(x) + cos(x))             # (i) parts result (BC)
