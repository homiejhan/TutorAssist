from sympy import *
x, s = symbols('x s', real=True)
def same(a, b, pts=None):
    if simplify(a - b) == 0: return True
    pts = pts or [0.1, 0.2]
    return all(abs(complex(N((a - b).subs(x, p)))) < 1e-12 for p in pts)
out = []
# key idea: the six formulas (sympy's own derivatives), checked at sample points in their domains
out.append(("asin", same(diff(asin(x), x), 1/sqrt(1 - x**2))))
out.append(("acos", same(diff(acos(x), x), -1/sqrt(1 - x**2))))
out.append(("atan", same(diff(atan(x), x), 1/(1 + x**2))))
out.append(("acot", same(diff(acot(x), x), -1/(1 + x**2))))
out.append(("asec (Demana range, both branches)", same(diff(acos(1/x), x), 1/(Abs(x)*sqrt(x**2 - 1)), [1.5, 3, -1.5, -3])))
out.append(("acsc", same(diff(asin(1/x), x), -1/(Abs(x)*sqrt(x**2 - 1)), [1.5, 3, -1.5, -3])))
# Demana: cos^-1 x = pi/2 - sin^-1 x (all |x|<=1); cot^-1 x = pi/2 - tan^-1 x defines Demana's cot^-1 (range (0, pi));
# sympy's acot uses range (-pi/2, pi/2], so compare it only for x > 0; csc^-1 x = pi/2 - sec^-1 x with sec^-1 x = acos(1/x)
out.append(("cofunction identities", all(abs(float(acos(v) - (pi/2 - asin(v)))) < 1e-12 for v in [-0.7, 0.3, 0.9])
            and all(abs(float(acot(v) - (pi/2 - atan(v)))) < 1e-12 for v in [0.3, 2, 9])
            and all(abs(float(asin(1/v) - (pi/2 - acos(1/v)))) < 1e-12 for v in [-3, 1.5, 4])
            and same(diff(pi/2 - atan(x), x), -1/(1 + x**2), [-2, 0.5])))
# A
out.append(("A", same(diff(asin(4*x), x), 4/sqrt(1 - 16*x**2), [0.1, -0.2, 0.24])))
# B
f = atan(x**2)
out.append(("B", f.subs(x, 1) == pi/4 and simplify(diff(f, x) - 2*x/(1 + x**4)) == 0 and diff(f, x).subs(x, 1) == 1))
fl = lambdify(x, f)
out.append(("B numeric", abs((fl(1.001) - fl(0.999))/0.002 - 1) < 5e-5))
# C: arcsec(2x) = acos(1/(2x))
yC = acos(1/(2*x))
out.append(("C", same(diff(yC, x), 1/(x*sqrt(4*x**2 - 1)), [0.6, 1, 4]) and simplify(diff(yC, x).subs(x, 1) - sqrt(3)/3) == 0))
# practice
out.append(("a", same(diff(asin(x/3), x), 1/sqrt(9 - x**2), [0.5, -2, 2.9])))
out.append(("b", same(diff(atan(5*x), x), 5/(1 + 25*x**2))))
out.append(("c", same(diff(acos(x**3), x), -3*x**2/sqrt(1 - x**6), [0.5, -0.9])))
out.append(("d", same(diff(acot(sqrt(x)), x), -1/(2*sqrt(x)*(1 + x)), [0.5, 3])))
out.append(("e", same(diff(x**2*atan(x), x), 2*x*atan(x) + x**2/(1 + x**2))))
out.append(("f", same(diff(acos(1/x**2), x), 2/(x*sqrt(x**4 - 1)), [1.2, 2, 5])))
yg = asin(x/2)
out.append(("g", yg.subs(x, 1) == pi/6 and simplify(diff(yg, x).subs(x, 1) - 1/sqrt(3)) == 0))
th = atan(s/20)
dth = diff(th, s)
out.append(("h", simplify(dth - 20/(400 + s**2)) == 0 and dth.subs(s, 20) == Rational(1, 40)))
for n, v in out: print(n, v)
