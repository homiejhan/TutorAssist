"""PC.4.5 checks: amplitude, period, key points, monotonicity/concavity, equations from graphs."""
import sympy as sp
pi, R = sp.pi, sp.Rational
x, t = sp.symbols('x t', real=True)
eq = lambda a, b: sp.simplify(a - b) == 0
def amp_period(expr):
    # expr = a*sin(bx) or a*cos(bx); recompute amplitude from max-min and period from sympy
    per = sp.periodicity(expr, x)
    vals = [expr.subs(x, per * k / 400) for k in range(401)]
    fv = [float(v) for v in vals]
    amp = (max(fv) - min(fv)) / 2
    return sp.nsimplify(round(amp, 9), [pi]), per
def keypts(expr, start=0):
    per = sp.periodicity(expr, x)
    return [(sp.simplify(start + per * k / 4), sp.simplify(expr.subs(x, start + per * k / 4))) for k in range(5)]
out = []
# Key idea facts
out.append(("sin/cos intercepts", all(sp.sin(n*pi) == 0 for n in range(-3, 4)) and all(sp.cos(pi/2 + n*pi) == 0 for n in range(-3, 4))))
d1, d2 = sp.diff(sp.sin(x), x), sp.diff(sp.sin(x), x, 2)
out.append(("sin inc (0,pi/2),(3pi/2,2pi); dec (pi/2,3pi/2)", all(d1.subs(x, v) > 0 for v in [0.3, 1.5, 4.8, 6.2]) and all(d1.subs(x, v) < 0 for v in [1.6, 3, 4.7])))
out.append(("sin concave down (0,pi), up (pi,2pi)", all(d2.subs(x, v) < 0 for v in [0.1, 1.5, 3.1]) and all(d2.subs(x, v) > 0 for v in [3.2, 4.7, 6.2])))
out.append(("cos x = sin(x + pi/2)", eq(sp.cos(x), sp.sin(x + pi/2))))
# Example A
a, p = amp_period(-3*sp.cos(x))
out.append(("A amp 3 period 2pi", a == 3 and p == 2*pi))
out.append(("A key points", [k[1] for k in keypts(-3*sp.cos(x))] == [-3, 0, 3, 0, -3]))
# Example B
a, p = amp_period(2*sp.sin(3*x))
out.append(("B amp 2 period 2pi/3", a == 2 and eq(p, 2*pi/3)))
out.append(("B key points", keypts(2*sp.sin(3*x)) == [(0, 0), (pi/6, 2), (pi/3, 0), (pi/2, -2), (2*pi/3, 0)]))
out.append(("B three cycles in 2pi", eq(2*pi / p, 3)))
# Example C
e = R(1, 2)*sp.cos(pi*x/4)
a, p = amp_period(e)
out.append(("C amp 1/2 period 8", a == R(1, 2) and p == 8))
out.append(("C key points", keypts(e) == [(0, R(1, 2)), (2, 0), (4, -R(1, 2)), (6, 0), (8, R(1, 2))]))
# Example D: plotted y = 4 sin 2x; read: max 4 at pi/4, period pi
e = 4*sp.sin(2*x)
out.append(("D period pi, max at pi/4 = 4, rises from 0", sp.periodicity(e, x) == pi and e.subs(x, pi/4) == 4 and sp.diff(e, x).subs(x, 0) > 0))
# mistakes
out.append(("cos 4x period pi/2; 2sin(-3x) = -2 sin 3x", sp.periodicity(sp.cos(4*x), x) == pi/2 and eq(2*sp.sin(-3*x), -2*sp.sin(3*x))))
# Practice (a)
res = [amp_period(e) for e in (5*sp.sin(x), -R(1, 2)*sp.cos(x), sp.sin(5*x), 3*sp.cos(x/2), -2*sp.sin(pi*x))]
out.append(("(a)", res == [(5, 2*pi), (R(1, 2), 2*pi), (1, 2*pi/5), (3, 4*pi), (2, 2)]))
out.append(("(b)", keypts(4*sp.sin(x/3)) == [(0, 0), (3*pi/2, 4), (3*pi, 0), (9*pi/2, -4), (6*pi, 0)]))
e = -2*sp.cos(2*x)
out.append(("(c) amp 2 period pi keypts range", amp_period(e) == (2, pi) and keypts(e) == [(0, -2), (pi/4, 0), (pi/2, 2), (3*pi/4, 0), (pi, -2)]))
d1, d2 = sp.diff(sp.cos(x), x), sp.diff(sp.cos(x), x, 2)
out.append(("(d) cos dec (0,pi) inc (pi,2pi); cd (0,pi/2),(3pi/2,2pi); cu (pi/2,3pi/2)",
            all(d1.subs(x, v) < 0 for v in [0.1, 1.5, 3.1]) and all(d1.subs(x, v) > 0 for v in [3.2, 4.7, 6.2]) and
            all(d2.subs(x, v) < 0 for v in [0.1, 1.5, 4.8, 6.2]) and all(d2.subs(x, v) > 0 for v in [1.6, 3, 4.6])))
b = sp.symbols('b', positive=True)
out.append(("(e)", sp.solve(sp.Eq(2*pi/b, 4*pi/5), b) == [R(5, 2)] and sp.solve(sp.Eq(2*pi/b, 10), b) == [pi/5] and amp_period(6*sp.sin(5*x/2)) == (6, 4*pi/5) and amp_period(R(1, 3)*sp.cos(pi*x/5)) == (R(1, 3), 10)))
e = -R(3, 2)*sp.cos(pi*x/3)
out.append(("(f) graph: min -1.5 at 0, period 6", e.subs(x, 0) == -R(3, 2) and sp.periodicity(e, x) == 6 and e.subs(x, 3) == R(3, 2)))
out.append(("(g)", eq(4*sp.sin(-2*x), -4*sp.sin(2*x)) and eq(5*sp.cos(-3*x), 5*sp.cos(3*x)) and amp_period(-4*sp.sin(2*x)) == (4, pi) and amp_period(5*sp.cos(3*x)) == (5, 2*pi/3)))
V = 170*sp.sin(120*pi*t)
per = sp.periodicity(V, t)
tmax = sp.solve(sp.Eq(120*pi*t, pi/2), t)[0]
out.append(("(h) amp 170, period 1/60, freq 60, tmax 1/240", per == R(1, 60) and 1/per == 60 and tmax == R(1, 240) and V.subs(t, tmax) == 170))
for n, ok in out:
    print(ok, n)
