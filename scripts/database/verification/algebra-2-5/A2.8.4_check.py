"""A2.8.4 Nonlinear systems — solve every system independently with sympy and compare to the lesson's answers."""
import sympy as sp
from sympy import sqrt, Rational as R
x, y, l, w = sp.symbols('x y l w', real=True)
res = []

def sols(e1, e2, vars=(x, y)):
    S = sp.solve([e1, e2], vars, dict=True)
    return sorted({(sp.nsimplify(s[vars[0]]), sp.nsimplify(s[vars[1]])) for s in S}, key=lambda p: (float(p[0]), float(p[1])))

# Example A
res.append(("ExA", sols(x**2 + y**2 - 25, x - y - 1) == [(-3, -4), (4, 3)]))
# Example B
S = sols(x**2 + 4*y**2 - 20, x**2 - y**2 - 5)
res.append(("ExB", S == sorted({(sx*2*sqrt(2), sy*sqrt(3)) for sx in (-1, 1) for sy in (-1, 1)}, key=lambda p: (float(p[0]), float(p[1])))))
# Example C
S = sols(y - x**2 + 3, x**2 + y**2 - 9)
res.append(("ExC", S == [(-sqrt(5), 2), (0, -3), (sqrt(5), 2)] and round(float(sqrt(5)), 3) == 2.236))
# Example D
res.append(("ExD", sols(x**2 + y**2 - 4, y - 2*x - 8) == [] and 32**2 - 4*5*60 == -176 and round(8/5**0.5, 1) == 3.6))
res.append(("ExD expand", sp.expand(x**2 + (2*x + 8)**2 - 4) == 5*x**2 + 32*x + 60))
# (a) conceptual: checked against Foerster p. 498 (line-quadratic two, quadratic-quadratic four) and Bezout-style counting
# (b)
res.append(("(b)", sols(x**2 + y**2 - 29, y - x - 3) == [(-5, -2), (2, 5)]))
# (c)
res.append(("(c)", sols(y - x**2 + 4, y - 2*x + 1) == [(-1, -3), (3, 5)]))
# (d)
res.append(("(d)", sols(x**2 + y**2 - 34, x**2 - y**2 - 16) == [(-5, -3), (-5, 3), (5, -3), (5, 3)]))
# (e)
S = sols(2*x**2 + 3*y**2 - 30, x**2 + y**2 - 11)
res.append(("(e)", S == sorted({(sx*sqrt(3), sy*2*sqrt(2)) for sx in (-1, 1) for sy in (-1, 1)}, key=lambda p: (float(p[0]), float(p[1])))))
# (f)
res.append(("(f)", sols(y - x**2, y - 4*x + 4) == [(2, 4)] and sp.factor(x**2 - 4*x + 4) == (x - 2)**2))
# (g)
res.append(("(g)", sols(x**2 + y**2 - 9, y - x - 6) == [] and sp.expand(x**2 + (x + 6)**2 - 9) == 2*x**2 + 12*x + 27 and 12**2 - 4*2*27 == -72))
# (h)
S = sols(2*l + 2*w - 34, l**2 + w**2 - 169, (l, w))
res.append(("(h)", S == [(5, 12), (12, 5)]))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
