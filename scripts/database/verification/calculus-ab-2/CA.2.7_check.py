from sympy import *
x, t = symbols('x t', positive=True)
X = symbols('X', real=True)
def nder(f, v, a):
    return (f.subs(v, a + Rational(1, 1000)) - f.subs(v, a - Rational(1, 1000))) / Rational(2, 1000)
out = []
# Key idea facts
out.append(diff(sin(X), X) == cos(X) and diff(cos(X), X) == -sin(X) and diff(exp(X), X) == exp(X) and diff(log(x), x) == 1/x)
h = symbols('h')
out.append(limit((sin(X + h) - sin(X)) / h, h, 0) == cos(X) and limit((exp(h) - 1) / h, h, 0) == 1)
out.append(limit(sin(h)/h, h, 0) == 1 and limit((cos(h) - 1)/h, h, 0) == 0)
out.append(simplify(expand_trig(sin(X + h)) - (sin(X)*cos(h) + cos(X)*sin(h))) == 0)
# graph text: sin has horizontal tangents at pi/2, 3pi/2 where cos = 0
out.append(cos(pi/2) == 0 and cos(3*pi/2) == 0)
# Example A
y = 3*sin(X) - 2*cos(X) + X**2
out.append(simplify(diff(y, X) - (3*cos(X) + 2*sin(X) + 2*X)) == 0 and diff(y, X).subs(X, 0) == 3)
out.append(abs(float(nder(y, X, 0)) - 3) < 1e-4)
# Example B
f = 4*exp(x) - 5*log(x) + 1/x
out.append(simplify(diff(f, x) - (4*exp(x) - 5/x - 1/x**2)) == 0 and simplify(diff(f, x).subs(x, 1) - (4*E - 6)) == 0)
out.append(abs(float(4*E - 6) - 4.873) < 1e-3 and abs(float(nder(f, x, 1)) - 4.873) < 1e-3)
# Example C
y1 = exp(X) + sin(X)
out.append(y1.subs(X, 0) == 1 and diff(y1, X).subs(X, 0) == 2)
y2 = 2*log(x) + x
out.append(y2.subs(x, 1) == 1 and diff(y2, x).subs(x, 1) == 3 and expand(1 + 3*(x - 1)) == 3*x - 2)
# Example D
f = X - 2*sin(X)
sols = solveset(Eq(diff(f, X), 0), X, Interval(0, 2*pi))
out.append(sols == FiniteSet(pi/3, 5*pi/3))
out.append(abs(float(f.subs(X, pi/3)) - (-0.68)) < 0.005 and abs(float(f.subs(X, 5*pi/3)) - 6.97) < 0.005)
out.append(diff(f, X).subs(X, 0) == -1 and diff(f, X).subs(X, pi) == 3)
# Practice
out.append(simplify(diff(5*sin(X) + 3*cos(X), X) - (5*cos(X) - 3*sin(X))) == 0)        # (a)
out.append(simplify(diff(2*exp(X) - X**3 + 7, X) - (2*exp(X) - 3*X**2)) == 0)          # (b)
out.append(simplify(diff(3*log(x) - 4/x + log(2), x) - (3/x + 4/x**2)) == 0)           # (c)
out.append(simplify(diff(6*cos(t) - 2*sqrt(t) + exp(2), t) - (-6*sin(t) - 1/sqrt(t))) == 0)  # (d)
out.append(simplify(diff(sin(X) + cos(X), X).subs(X, pi/4)) == 0)                       # (e)
yf = 3*exp(X) - 2*X                                                                   # (f)
out.append(yf.subs(X, 0) == 3 and diff(yf, X).subs(X, 0) == 1)
sols = solveset(Eq(diff(2*sin(X) + X, X), 0), X, Interval.Ropen(0, 2*pi))            # (g)
out.append(sols == FiniteSet(2*pi/3, 4*pi/3))
s = 4*cos(X) + 2                                                                       # (h)
v = diff(s, X)
out.append(v == -4*sin(X) and v.subs(X, pi/6) == -2 and min([r for r in solveset(Eq(v, 0), X, Interval.open(0, 10))]) == pi
           and s.subs(X, pi) == -2)
for i, val in enumerate(out, 1):
    print(i, bool(val))
