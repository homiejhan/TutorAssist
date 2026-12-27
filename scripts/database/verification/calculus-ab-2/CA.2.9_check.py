from sympy import *
x, t = symbols('x t', positive=True)
X = symbols('X', real=True)
def nder(f, v, a):
    return (f.subs(v, a + Rational(1, 1000)) - f.subs(v, a - Rational(1, 1000))) / Rational(2, 1000)
out = []
# Example A
f = (3*X - 2)/(X**2 + 1)
out.append(simplify(diff(f, X) - (-3*X**2 + 4*X + 3)/(X**2 + 1)**2) == 0 and diff(f, X).subs(X, 0) == 3)
out.append(abs(float(nder(f, X, 0)) - 3) < 1e-4)
# Example B
y = exp(X)/(X + 2)
out.append(simplify(diff(y, X) - exp(X)*(X + 1)/(X + 2)**2) == 0 and solve(diff(y, X), X) == [-1]
           and y.subs(X, -1) == exp(-1))
out.append(diff(y, X).subs(X, 0) == Rational(1, 4) and abs(float(nder(y, X, 0)) - 0.25) < 1e-4)
# Example C
g = (x**3 - 5*sqrt(x))/x**2
out.append(simplify(g - (x - 5*x**Rational(-3, 2))) == 0
           and simplify(diff(g, x) - (1 + Rational(15, 2)/(x**2*sqrt(x)))) == 0)
k = 5/(3*x**4)
out.append(simplify(diff(k, x) + Rational(20, 3)/x**5) == 0
           and simplify((3*x**4*0 - 5*12*x**3)/(9*x**8) + Rational(20, 3)/x**5) == 0)
# Example D table
f1, fp1, g1, gp1 = 4, -2, 2, 3
out.append(Rational(g1*fp1 - f1*gp1, g1**2) == -4 and Rational(1*gp1 - g1*1, 1) == 1
           and Rational(f1*gp1 - g1*fp1, g1**2) == 4)
F, G = Function('F'), Function('G')
vals = {Subs(Derivative(F(X), X), X, 1): fp1, Subs(Derivative(G(X), X), X, 1): gp1, F(1): f1, G(1): g1}
out.append(simplify(diff(F(X)/G(X), X).subs(X, 1).subs(vals)) == -4 and simplify(diff(G(X)/X, X).subs(X, 1).subs(vals)) == 1)
# Common mistake example: x^2/(x+1)
out.append(simplify(diff(X**2/(X + 1), X) - (X**2 + 2*X)/(X + 1)**2) == 0)
# Practice
out.append(simplify(diff((2*X + 5)/(X - 3), X) + 11/(X - 3)**2) == 0)                   # (a)
out.append(simplify(diff(X**2/(X**2 + 4), X) - 8*X/(X**2 + 4)**2) == 0)                 # (b)
out.append(simplify(diff(cos(x)/x, x) + (x*sin(x) + cos(x))/x**2) == 0)                  # (c)
out.append(simplify(diff((X + 1)/exp(X), X) + X/exp(X)) == 0)                            # (d)
h = log(t)/t                                                                            # (e)
out.append(simplify(diff(h, t) - (1 - log(t))/t**2) == 0 and solve(diff(h, t), t) == [E] and h.subs(t, E) == exp(-1))
out.append(simplify(diff((4*x**3 - 2*x + 7)/x, x) - (8*x - 7/x**2)) == 0
           and simplify(diff(3/(5*x**2), x) + Rational(6, 5)/x**3) == 0)                # (f)
vals2 = {Subs(Derivative(F(X), X), X, 2): 3, Subs(Derivative(G(X), X), X, 2): -4, F(2): -1, G(2): 2}  # (g)
out.append(simplify(diff(F(X)/G(X), X).subs(X, 2).subs(vals2)) == Rational(1, 2)
           and simplify(diff(G(X)/F(X), X).subs(X, 2).subs(vals2)) == -2)
yh = (X**2 + 1)/(X + 1)                                                                 # (h)
m = diff(yh, X).subs(X, 1)
out.append(yh.subs(X, 1) == 1 and m == Rational(1, 2) and expand(1 + m*(X - 1)) == X/2 + Rational(1, 2)
           and simplify(diff(yh, X) - (X**2 + 2*X - 1)/(X + 1)**2) == 0)
for i, v in enumerate(out, 1):
    print(i, bool(v))
