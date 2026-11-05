from sympy import *
x = symbols('x', positive=True)
X = symbols('X', real=True)

def nder(f, a):
    return (f.subs(x, a + Rational(1, 1000)) - f.subs(x, a - Rational(1, 1000))) / Rational(2, 1000)

out = []
# Example A
y = 4*x**5 - 3*x**3 + 7*x - 9
out.append(expand(diff(y, x)) == 20*x**4 - 9*x**2 + 7 and diff(y, x).subs(x, 1) == 18)
out.append(abs(float(nder(y, 1)) - 18.0001) < 1e-4)
# Example B
f = 6*sqrt(x) - 4/x**2 + 1/(3*x)
out.append(simplify(diff(f, x) - (3/sqrt(x) + 8/x**3 - 1/(3*x**2))) == 0)
out.append(diff(f, x).subs(x, 1) == Rational(32, 3) and abs(float(nder(f, 1)) - 10.6667) < 1e-3)
# Example C
g = (x**3 - 4*x + 2*sqrt(x)) / x
out.append(simplify(g - (x**2 - 4 + 2*x**Rational(-1, 2))) == 0)
out.append(simplify(diff(g, x) - (2*x - 1/(x*sqrt(x)))) == 0 and diff(g, x).subs(x, 1) == 1)
k = (x**2 + 3)*(2*x - 1)
out.append(expand(k) == 2*x**3 - x**2 + 6*x - 3 and expand(diff(k, x)) == 6*x**2 - 2*x + 6 and diff(k, x).subs(x, 1) == 10)
out.append(abs(float(nder(g, 1)) - 1) < 1e-4 and abs(float(nder(k, 1)) - 10) < 1e-4)
# Example D (real x)
y = X**3 - 6*X**2 + 9*X + 1
yp = diff(y, X)
out.append(yp == 3*X**2 - 12*X + 9 and y.subs(X, 0) == 1 and yp.subs(X, 0) == 9)
out.append(set(solve(yp, X)) == {1, 3} and y.subs(X, 1) == 5 and y.subs(X, 3) == 1)
# Practice
out.append(expand(diff(3*X**4 - 2*X**3 + 5*X - 8, X)) == 12*X**3 - 6*X**2 + 5)        # (a)
out.append(simplify(diff(8*cbrt(x) - 5/x, x) - (8/(3*cbrt(x**2)) + 5/x**2)) == 0)        # (b)
out.append(simplify(diff(4/x**3 - 1/(2*sqrt(x)), x) - (-12/x**4 + 1/(4*x*sqrt(x)))) == 0)  # (c)
out.append(simplify(diff(x**pi + pi**2, x) - pi*x**(pi - 1)) == 0)                        # (d)
out.append(expand(diff((X**2 - 3)*(2*X + 1), X)) == 6*X**2 + 2*X - 6
           and expand((X**2 - 3)*(2*X + 1)) == 2*X**3 + X**2 - 6*X - 3)                  # (e)
yf = (x**4 - 2*x**2 + 6) / (2*x**2)                                                     # (f)
out.append(simplify(yf - (x**2/2 - 1 + 3/x**2)) == 0 and simplify(diff(yf, x) - (x - 6/x**3)) == 0)
yg = 2*sqrt(x) + x                                                                       # (g)
m = diff(yg, x).subs(x, 4)
out.append(yg.subs(x, 4) == 8 and m == Rational(3, 2) and expand(8 + m*(x - 4)) == Rational(3, 2)*x + 2)
yh = X**3 - 3*X                                                                          # (h)
pts = [(s, yh.subs(X, s)) for s in solve(Eq(diff(yh, X), 9), X)]
out.append(set(pts) == {(2, 2), (-2, -2)})
for i, v in enumerate(out, 1):
    print(i, bool(v))
