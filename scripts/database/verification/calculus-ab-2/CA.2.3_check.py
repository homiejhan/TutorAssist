from sympy import *
x, h = symbols('x h')

def D(f):
    return simplify(limit((f.subs(x, x + h) - f) / h, h, 0))

out = []
# Example A
f = 2*x**2 - 3*x
out.append(expand(f.subs(x, x + h) - f) == expand(h*(4*x + 2*h - 3)))
out.append(D(f) == 4*x - 3 and D(f).subs(x, 2) == 5)
out.append(abs((f.subs(x, 2.001) - f.subs(x, 2)) / 0.001 - 5.002) < 1e-6)
# Example B
f = 3 / (x + 1)
out.append(simplify(f.subs(x, x + h) - f + 3*h/((x + h + 1)*(x + 1))) == 0)
out.append(simplify(D(f) + 3/(x + 1)**2) == 0)
# Example C
f = sqrt(x - 3)
out.append(simplify(D(f) - 1/(2*sqrt(x - 3))) == 0 and D(f).subs(x, 7) == Rational(1, 4))
out.append(abs((sqrt(4.001) - 2) / 0.001 - 0.24998) < 1e-5)
# Example D: f = x^3 - 3x, horizontal tangents at -1 (f=2), 1 (f=-2); table of slopes
f = x**3 - 3*x
fp = D(f)
out.append(fp == 3*x**2 - 3 and f.subs(x, -1) == 2 and f.subs(x, 1) == -2)
out.append([fp.subs(x, k) for k in (-2, -1, 0, 1, 2)] == [9, 0, -3, 0, 9])
out.append(expand(f.subs(x, x + h) - f) == expand(3*x**2*h + 3*x*h**2 + h**3 - 3*h))
# Practice
out.append(D(5*x - x**2) == 5 - 2*x)                                   # (a)
out.append(D(x**3 + 2*x) == 3*x**2 + 2)                                # (b)
g = x / (x + 3)                                                        # (c)
out.append(simplify(D(g) - 3/(x + 3)**2) == 0
           and simplify(g.subs(x, x + h) - g - 3*h/((x + h + 3)*(x + 3))) == 0)
f = sqrt(4*x + 1)                                                      # (d)
out.append(simplify(D(f) - 2/sqrt(4*x + 1)) == 0)
y = x**2 + 5*x                                                         # (e)
out.append(D(y) == 2*x + 5 and D(y).subs(x, -2) == 1 and solve(D(y), x) == [Rational(-5, 2)])
# (f) piecewise linear through (-3,-1),(-1,3),(2,3),(4,-1)
pts = [(-3, -1), (-1, 3), (2, 3), (4, -1)]
sl = [Rational(pts[i+1][1] - pts[i][1], pts[i+1][0] - pts[i][0]) for i in range(3)]
out.append(sl == [2, 0, -2])
# graph pieces match the points
out.append(all([2*X + 5 == Y for X, Y in pts[:2]]) and all([-2*X + 7 == Y for X, Y in pts[2:]]))
# (g) f = x^3 - 3x^2 + 2 ; f' = 3x^2 - 6x = graph C
f = x**3 - 3*x**2 + 2
fp = D(f)
out.append(expand(fp) == 3*x**2 - 6*x and set(solve(fp, x)) == {0, 2} and fp.subs(x, 1) < 0)
A = -3*x**2 + 6*x; B = 3*x**2 - 3
out.append(A.subs(x, 1) > 0 and set(solve(B, x)) == {-1, 1})
out.append(f.subs(x, 0) == 2 and f.subs(x, 2) == -2)
for i, v in enumerate(out, 1):
    print(i, bool(v))
