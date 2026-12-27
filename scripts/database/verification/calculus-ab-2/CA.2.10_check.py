from sympy import *
X = symbols('X', real=True)
out = []
# Key idea derivations and table
out.append(simplify(diff(tan(X), X) - sec(X)**2) == 0)
out.append(simplify((cos(X)*cos(X) - sin(X)*(-sin(X)))/cos(X)**2 - sec(X)**2) == 0)
out.append(simplify((sin(X)*0 - 1*cos(X))/sin(X)**2 + csc(X)*cot(X)) == 0 and simplify(diff(csc(X), X) + csc(X)*cot(X)) == 0)
out.append(simplify(diff(cot(X), X) + csc(X)**2) == 0 and simplify(diff(sec(X), X) - sec(X)*tan(X)) == 0)
# Example A
out.append(simplify((cos(X)*0 - 1*(-sin(X)))/cos(X)**2 - sec(X)*tan(X)) == 0)
nd = (sec(pi/4 + Rational(1, 1000)) - sec(pi/4 - Rational(1, 1000))) / Rational(2, 1000)
out.append(simplify(sec(pi/4)*tan(pi/4) - sqrt(2)) == 0 and abs(float(nd) - 1.4142) < 1e-4)
# Example B
out.append(simplify(diff(X*tan(X), X) - (tan(X) + X*sec(X)**2)) == 0 and diff(X*tan(X), X).subs(X, 0) == 0)
out.append(simplify(diff(3*csc(X) - 2*cot(X), X) - (-3*csc(X)*cot(X) + 2*csc(X)**2)) == 0)
# Example C
m = diff(tan(X), X).subs(X, pi/4)
out.append(tan(pi/4) == 1 and simplify(m - 2) == 0)
T = 1 + 2*(X - pi/4); N = 1 - Rational(1, 2)*(X - pi/4)
out.append(simplify(T - (2*X + 1 - pi/2)) == 0 and simplify(N - (-X/2 + 1 + pi/8)) == 0)
# Example D
y = 2*sec(X) - tan(X)
yp = diff(y, X)
out.append(simplify(yp - sec(X)*(2*tan(X) - sec(X))) == 0)
sols = solveset(Eq(2*sin(X), 1), X, Interval.open(-pi/2, pi/2))
out.append(sols == FiniteSet(pi/6) and simplify(yp.subs(X, pi/6)) == 0 and simplify(y.subs(X, pi/6) - sqrt(3)) == 0)
# numeric scan: only one zero of y' on the interval
import numpy as np
f = lambdify(X, yp, 'numpy'); xs = np.linspace(-1.5, 1.5, 30001); v = f(xs)
out.append(int(np.sum(np.sign(v[:-1]) != np.sign(v[1:]))) == 1)
# Common mistake: sec^2(pi/3) = 4
out.append(sec(pi/3)**2 == 4)
# Practice
out.append(simplify((sin(X)*(-sin(X)) - cos(X)*cos(X))/sin(X)**2 + csc(X)**2) == 0)              # (a)
out.append(simplify((diff(4*tan(X) - 3*cot(X), X) - (4*sec(X)**2 + 3*csc(X)**2)).rewrite(cos)) == 0)            # (b)
out.append(simplify(diff(X**2*sec(X), X) - X*sec(X)*(2 + X*tan(X))) == 0)                        # (c)
out.append(simplify(diff(csc(X) - 5*X + pi, X) - (-csc(X)*cot(X) - 5)) == 0)                     # (d)
out.append(simplify(diff(tan(X)/X, X) - (X*sec(X)**2 - tan(X))/X**2) == 0)                       # (e)
out.append(simplify(diff(sec(X), X).subs(X, pi/3) - 2*sqrt(3)) == 0)                             # (f)
yg = csc(X) + 2                                                                                  # (g)
mg = diff(yg, X).subs(X, pi/6)
out.append(yg.subs(X, pi/6) == 4 and simplify(mg + 2*sqrt(3)) == 0
           and simplify(4 + mg*(X - pi/6) - (-2*sqrt(3)*X + 4 + sqrt(3)*pi/3)) == 0)
yh = X + 2*cot(X)                                                                                # (h)
sols = solveset(Eq(simplify(diff(yh, X)), -1), X, Interval.open(0, pi))
out.append(sols == FiniteSet(pi/2) and yh.subs(X, pi/2) == pi/2)
for i, val in enumerate(out, 1):
    print(i, bool(val))
