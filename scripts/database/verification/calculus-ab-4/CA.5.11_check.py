from sympy import *
x, y = symbols('x y', real=True)
out = []

def implicit(F):
    """dy/dx and d2y/dx2 for F(x, y) = 0, computed independently via idiff."""
    return idiff(F, y, x), idiff(F, y, x, 2)

def tangents(F, dydx):
    N, D = fraction(together(dydx))
    hor = [s for s in solve([N, F], [x, y], dict=True) if simplify(D.subs(s)) != 0]
    ver = [s for s in solve([D, F], [x, y], dict=True) if simplify(N.subs(s)) != 0]
    return {(s[x], s[y]) for s in hor}, {(s[x], s[y]) for s in ver}

# Example A
F = 4*x**2 + 2*x*y + y**2 - 12
d1, d2 = implicit(F)
out.append(("A dy/dx", simplify(d1 + (4*x + y)/(x + y)) == 0))
h, v = tangents(F, d1)
out.append(("A horizontal", h == {(1, -4), (-1, 4)}))
out.append(("A vertical", v == {(2, -2), (-2, 2)}))
for sgn in (1, -1):
    yy = -x + sgn*sqrt(12 - 3*x**2)
    out.append(("A half on curve", simplify(F.subs(y, yy)) == 0))
# Example B
F = x**3 + 2*y**3 - 10
d1, d2 = implicit(F)
out.append(("B dy/dx", simplify(d1 + x**2/(2*y**2)) == 0))
out.append(("B d2 form", simplify(d2 - (-x*(2*y**3 + x**3)/(2*y**5))) == 0 and simplify((-x*(2*y**3 + x**3)/(2*y**5)).subs(x**3, 10 - 2*y**3) + 5*x/y**5) == 0))
out.append(("B at (2,1)", d1.subs({x: 2, y: 1}) == -2 and d2.subs({x: 2, y: 1}) == -10))
yx = ((10 - x**3)/2)**Rational(1, 3)
out.append(("B direct", abs(float(diff(yx, x, 2).subs(x, 2)) + 10) < 1e-9))
# Example C
F = y**2 - 2*x*y + 2*x**2 - 4
d1, d2 = implicit(F)
out.append(("C dy/dx", simplify(d1 - (y - 2*x)/(y - x)) == 0))
h, v = tangents(F, d1)
out.append(("C horizontal", h == {(sqrt(2), 2*sqrt(2)), (-sqrt(2), -2*sqrt(2))}))
out.append(("C classify", simplify(d2.subs({x: sqrt(2), y: 2*sqrt(2)}) + sqrt(2)) == 0 and simplify(d2.subs({x: -sqrt(2), y: -2*sqrt(2)}) - sqrt(2)) == 0))
top = x + sqrt(4 - x**2)
out.append(("C top half", simplify(F.subs(y, top)) == 0 and solve(diff(top, x), x) == [sqrt(2)] and simplify(top.subs(x, sqrt(2)) - 2*sqrt(2)) == 0))
# y^2 = x^3 cusp note
out.append(("mistake 0/0", simplify(idiff(y**2 - x**3, y, x) - 3*x**2/(2*y)) == 0))
# Practice a,b
F = x**2 - 2*x*y + 4*y**2 - 12
d1, d2 = implicit(F)
out.append(("a/b dy/dx", simplify(d1 - (y - x)/(4*y - x)) == 0))
h, v = tangents(F, d1)
out.append(("a", h == {(2, 2), (-2, -2)}))
out.append(("b", v == {(4, 1), (-4, -1)}))
# c
F = y**2 - x**2 - 4
d1, d2 = implicit(F)
out.append(("c", simplify((d2 - 4/y**3).subs(x**2, y**2 - 4)) == 0 and d2.subs({x: 0, y: 2}) == Rational(1, 2) and d2.subs({x: 0, y: -2}) == Rational(-1, 2)))
# d
F = x*y**2 - 4
d1, d2 = implicit(F)
out.append(("d", d1.subs({x: 1, y: 2}) == -1 and simplify(d2.subs({x: 1, y: 2})) == Rational(3, 2)))
# e
F = y**2 - 4*x*y + 5*x**2 - 5
d1, d2 = implicit(F)
out.append(("e dy/dx", simplify(d1 - (2*y - 5*x)/(y - 2*x)) == 0))
h, v = tangents(F, d1)
out.append(("e horizontal", h == {(2, 5), (-2, -5)}))
out.append(("e classify", simplify(d2.subs({x: 2, y: 5})) == -5 and simplify(d2.subs({x: -2, y: -5})) == 5))
# f
F = y**2 - x**3 - x**2
d1, d2 = implicit(F)
out.append(("f dy/dx", simplify(d1 - (3*x**2 + 2*x)/(2*y)) == 0))
h, v = tangents(F, d1)
out.append(("f horizontal", h == {(Rational(-2, 3), 2*sqrt(3)/9), (Rational(-2, 3), -2*sqrt(3)/9)}))
out.append(("f vertical", v == {(-1, 0)}))
out.append(("f origin 0/0", F.subs({x: 0, y: 0}) == 0))
# g
F = x**2 + 3*y**2 - 12
d1, d2 = implicit(F)
out.append(("g", simplify((d2 + Rational(4, 3)/y**3).subs(x**2, 12 - 3*y**2)) == 0 and F.subs({x: 3, y: 1}) == 0 and d2.subs({x: 3, y: 1}) == Rational(-4, 3)))
for n, val in out:
    print(val, n)
