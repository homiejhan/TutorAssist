from sympy import *
x, t = symbols('x t', positive=True)
X = symbols('X', real=True)
def nder(f, v, a):
    return (f.subs(v, a + Rational(1, 1000)) - f.subs(v, a - Rational(1, 1000))) / Rational(2, 1000)
out = []
# key idea counterexample
out.append(diff(X*X, X) == 2*X and diff(X, X)*diff(X, X) == 1)
# Key idea area picture: (u+du)(v+dv) - uv = u dv + v du + du dv (checked against Stewart-ET §3.2 Figure 1)
u_, v_, du_, dv_ = symbols('u v du dv')
out.append(expand((u_ + du_)*(v_ + dv_) - u_*v_ - (u_*dv_ + v_*du_ + du_*dv_)) == 0)
# Example A
y = X**3*sin(X)
out.append(simplify(diff(y, X) - (3*X**2*sin(X) + X**3*cos(X))) == 0)
out.append(abs(float(diff(y, X).subs(X, 1)) - 3.0647) < 1e-4 and abs(float(nder(y, X, 1)) - 3.0647) < 1e-4)
# Example B
f = (2*X + 1)*exp(X)
out.append(simplify(diff(f, X) - exp(X)*(2*X + 3)) == 0 and solve(diff(f, X), X) == [Rational(-3, 2)])
out.append(diff(f, X).subs(X, 0) == 3 and abs(float(nder(f, X, 0)) - 3) < 1e-4)
# Example C
g = sqrt(x)*log(x)
out.append(simplify(diff(g, x) - (log(x) + 2)/(2*sqrt(x))) == 0 and diff(g, x).subs(x, 1) == 1)
out.append(abs(float(nder(g, x, 1)) - 1) < 1e-4)
# Example D (table): use concrete functions matching the table at x=2
fv, fp, gv, gp = 3, -1, 4, 5
out.append(fp*gv + fv*gp == 11 and 2*2*fv + 2**2*fp == 8 and fp*gp == -5)
# symbolic confirmation with generic functions
F, G = Function('F'), Function('G')
hp = diff(F(X)*G(X), X).subs(X, 2)
vals = {Subs(Derivative(F(X), X), X, 2): fp, Subs(Derivative(G(X), X), X, 2): gp, F(2): fv, G(2): gv}
out.append(hp.subs(vals) == 11)
kp = diff(X**2*F(X), X).subs(X, 2).subs(vals)
out.append(kp == 8)
# Practice
out.append(simplify(diff(X**4*cos(X), X) - (4*X**3*cos(X) - X**4*sin(X))) == 0)             # (a)
out.append(simplify(diff((X**2 - 1)*exp(X), X) - exp(X)*(X**2 + 2*X - 1)) == 0)              # (b)
out.append(simplify(diff(t**2*log(t), t) - t*(2*log(t) + 1)) == 0)                           # (c)
out.append(simplify(diff(exp(X)*sin(X), X) - exp(X)*(sin(X) + cos(X))) == 0)                 # (d)
h = 3*sqrt(x)*(x**2 + 1)                                                                     # (e)
pr = 3/(2*sqrt(x))*(x**2 + 1) + 3*sqrt(x)*2*x
ex = diff(3*x**Rational(5, 2) + 3*x**Rational(1, 2), x)
out.append(simplify(pr - (15*x**2 + 3)/(2*sqrt(x))) == 0 and simplify(ex - (15*x**2 + 3)/(2*sqrt(x))) == 0
           and simplify(diff(h, x) - pr) == 0)
vals1 = {Subs(Derivative(F(X), X), X, 1): -3, Subs(Derivative(G(X), X), X, 1): 4, F(1): 2, G(1): 5}   # (f)
out.append(diff(F(X)*G(X), X).subs(X, 1).subs(vals1) == -7 and diff(4*X*F(X), X).subs(X, 1).subs(vals1) == -4)
yg = X*sin(X)                                                                                # (g)
m = diff(yg, X).subs(X, pi/2)
out.append(yg.subs(X, pi/2) == pi/2 and m == 1 and simplify(pi/2 + m*(X - pi/2) - X) == 0)
yh = X**2*exp(X)                                                                             # (h)
out.append(set(solve(diff(yh, X), X)) == {0, -2} and yh.subs(X, -2) == 4*exp(-2) and yh.subs(X, 0) == 0)
for i, v in enumerate(out, 1):
    print(i, bool(v))
