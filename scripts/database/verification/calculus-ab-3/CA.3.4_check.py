from sympy import *
x, y = symbols('x y', real=True)
out = []
def inv_deriv(f, a, guess):
    """(f^-1)'(a) computed independently: solve f(b) = a numerically, then 1/f'(b)."""
    b = nsolve(f - a, x, guess)
    return b, 1/diff(f, x).subs(x, b)
def close(u, v, tol=1e-10): return abs(float(u) - float(v)) < tol
# A
f = x**3 + 3*x + 2
b, d = inv_deriv(f, 6, 0.5)
out.append(("A", close(b, 1) and close(d, Rational(1, 6)) and solve(diff(f, x), x) == []))
fl = lambdify(x, f)
out.append(("A numeric", abs(fl(1.001) - 6.006003) < 1e-6 and abs(0.001/(fl(1.001) - 6) - 0.1666) < 1e-4))
# B table
F = {1: 3, 2: 5, 3: 8, 4: 12}; Fp = {1: 1, 2: 3, 3: 4, 4: 6}
g = {v: k for k, v in F.items()}
out.append(("B g'(5)", Rational(1, Fp[g[5]]) == Rational(1, 3)))
out.append(("B tangent", g[8] == 3 and Rational(1, Fp[g[8]]) == Rational(1, 4)))
# C
f = x**2/4 + 1
finv = 2*sqrt(x - 1)
out.append(("C inverse correct", simplify(f.subs(x, finv) - x) == 0))
out.append(("C slope", f.subs(x, 4) == 5 and 1/diff(f, x).subs(x, 4) == Rational(1, 2) and diff(finv, x).subs(x, 5) == Rational(1, 2)))
out.append(("C tangent lines", expand(5 + 2*(x - 4)) == 2*x - 3 and expand(4 + Rational(1, 2)*(x - 5)) == x/2 + Rational(3, 2)))
# D
out.append(("D", diff(x**3, x).subs(x, 0) == 0 and limit(diff(cbrt(x), x), x, 0, '+') == oo))
# practice
for name, f, a, guess, ans, bexp in [("a", x**3 + x + 1, 3, 0.3, Rational(1, 4), 1),
                                    ("b", x**5 + 3*x**3 + 2, -2, -0.7, Rational(1, 14), -1),
                                    ("c", exp(2*x) + x, 1, 0.3, Rational(1, 3), 0),
                                    ("d", 3*x + sin(x), 3*pi, 3.0, Rational(1, 2), pi)]:
    b, d = inv_deriv(f, a, guess)
    out.append((name, close(b, bexp) and close(d, ans)))
# monotonic: f' >= 0 on a fine grid, zero at most at isolated points -> f increasing, one-to-one
import numpy as np
grid = np.linspace(-20, 20, 40001)
ok = True
for f in [x**3 + x + 1, x**5 + 3*x**3 + 2, exp(2*x) + x, 3*x + sin(x)]:
    dv = lambdify(x, diff(f, x), 'numpy')(grid)
    ok = ok and dv.min() >= 0 and (dv == 0).sum() <= 1
out.append(("a-d increasing", ok))
# e
F = {0: 1, 1: 4, 2: 6, 3: 9}; Fp = {0: 2, 1: 5, 2: 3, 3: 4}
g = {v: k for k, v in F.items()}
out.append(("e g'(4)", Rational(1, Fp[g[4]]) == Rational(1, 5)))
out.append(("e tangent", expand(g[6] + Rational(1, Fp[g[6]])*(x - 6)) == x/3))
# f
out.append(("f", expand(2 + Rational(1, 4)*(x - 7)) == x/4 + Rational(1, 4) and (4*2 - 1) == 7))
# g
f = x**2 + 4
finv = sqrt(x - 4)
out.append(("g", simplify(f.subs(x, finv) - x) == 0 and f.subs(x, 3) == 13 and 1/diff(f, x).subs(x, 3) == Rational(1, 6) and diff(finv, x).subs(x, 13) == Rational(1, 6)))
# h: units ft per ft^3
fh = {3: 120}; fph = {3: 50}; gh = {v: k for k, v in fh.items()}
out.append(("h", Rational(1, fph[gh[120]]) == Rational(1, 50) and float(Rational(1, 50)) == 0.02))
for n, v in out: print(n, v)
