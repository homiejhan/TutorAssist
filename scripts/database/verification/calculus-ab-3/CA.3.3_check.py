from sympy import *
x = symbols('x')
Y = Function('y')(x)
yy = symbols('yy')
def implicit(lhs, rhs):
    """dy/dx from the equation lhs = rhs, computed independently with sympy's idiff."""
    return idiff(lhs - rhs, yy, x)
def same(a, b): return simplify(a - b) == 0
out = []
# A
d = implicit(x**2 + 4*yy**2, 25)
out.append(("A formula", same(d, -x/(4*yy))))
out.append(("A slope", d.subs({x: 3, yy: 2}) == Rational(-3, 8)))
out.append(("A explicit", diff(sqrt(25 - x**2)/2, x).subs(x, 3) == Rational(-3, 8)))
out.append(("A tangent", expand(2 + Rational(-3, 8)*(x - 3)) == Rational(-3, 8)*x + Rational(25, 8)))
# B
eqB = x**2 + x*yy - yy**3 - 5
out.append(("B point", eqB.subs({x: 2, yy: 1}) == 0))
d = implicit(x**2 + x*yy - yy**3, 5)
out.append(("B formula", same(d, (2*x + yy)/(3*yy**2 - x))))
out.append(("B slope", d.subs({x: 2, yy: 1}) == 5))
out.append(("B lines", expand(1 + 5*(x - 2)) == 5*x - 9 and expand(1 - Rational(1, 5)*(x - 2)) == -x/5 + Rational(7, 5)))
y1 = float(nsolve(eqB.subs(x, 2.001), yy, 1)); y0 = float(nsolve(eqB.subs(x, 1.999), yy, 1))
print("  B numeric", y1, y0)
out.append(("B numeric", round(y1, 5) == 1.00493 and round(y0, 5) == 0.99493 and abs((y1 - y0)/0.002 - 5) < 0.005))
# C
d = implicit(x*exp(yy) + yy, 2)
out.append(("C formula", same(d, -exp(yy)/(x*exp(yy) + 1))))
out.append(("C slope", (x*exp(yy) + yy).subs({x: 2, yy: 0}) == 2 and d.subs({x: 2, yy: 0}) == Rational(-1, 3)))
# practice
d = implicit(x**2 + yy**2, 169)
out.append(("a", same(d, -x/yy) and (25 + 144 == 169) and d.subs({x: 5, yy: -12}) == Rational(5, 12)))
out.append(("b", same(implicit(yy**3 - 2*x**2, 5*x), (4*x + 5)/(3*yy**2))))
out.append(("c", same(implicit(x**2*yy + 3*yy, 4*x), (4 - 2*x*yy)/(x**2 + 3))))
out.append(("d", same(implicit(cos(yy) + 2*yy, x**2), 2*x/(2 - sin(yy)))))
out.append(("e", same(implicit(exp(2*yy), x**2 + yy), 2*x/(2*exp(2*yy) - 1))))
d = implicit(x**2 - x*yy + 2*yy**2, 8)
out.append(("f", (4 - 4 + 8 == 8) and same(d, (yy - 2*x)/(4*yy - x)) and d.subs({x: 2, yy: 2}) == Rational(-1, 3)
            and expand(2 - Rational(1, 3)*(x - 2)) == -x/3 + Rational(8, 3)))
d = implicit(x*yy**2 + yy, 6)
m = d.subs({x: 1, yy: 2})
out.append(("g", (1*4 + 2 == 6) and same(d, -yy**2/(2*x*yy + 1)) and m == Rational(-4, 5)
            and expand(2 + (-1/m)*(x - 1)) == Rational(5, 4)*x + Rational(3, 4)))
d = implicit(yy**2, x + 5)
out.append(("h", same(d, 1/(2*yy)) and 9 == 4 + 5 and d.subs(yy, 3) == Rational(1, 6) and d.subs(yy, -3) == Rational(-1, 6)))
for n, v in out: print(n, v)
