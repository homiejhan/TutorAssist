"""A2.1.6 check — y = A|x-h|+k: vertex, slopes, intercepts, graphical solutions.
Definition |x| and the 'two numbers whose absolute value is c' rule checked against
Foerster-AT §1-3 p.12 and §1-5 p.23."""
import sympy as sp
x, A = sp.symbols('x A', real=True)
res = []
def slope_right(expr, h):  # slope of the right arm, from h to h+1
    return expr.subs(x, h + 1) - expr.subs(x, h)
# Example A
yA = -2 * abs(x - 1) + 4
res.append(("ExA", yA.subs(x, 1) == 4 and slope_right(yA, 1) == -2 and (yA.subs(x, 0) - yA.subs(x, 1)) == -2 and yA.subs(x, 0) == 2
            and set(sp.solve(yA, x)) == {-1, 3} and sp.maximum(yA, x) == 4))
# Example B
yB = abs(2 * x + 6) - 1
# Ex B picture: window x -6..1, y -2..6 holds the vertex, the two plotted points and all intercepts
xiB = sorted(sp.solve(sp.Eq(2 * (x + 3) , 1), x) + sp.solve(sp.Eq(2 * (x + 3), -1), x))
res.append(("ExB graph", xiB == [sp.Rational(-7, 2), sp.Rational(-5, 2)] and all(yB.subs(x, r) == 0 for r in xiB) and yB.subs(x, 0) == 5
            and all(-6 <= px <= 1 and -2 <= py <= 6 for px, py in [(-3, -1), (-2, 1), (-4, 1), (0, 5), (-3.5, 0), (-2.5, 0)])))
res.append(("ExB", sp.simplify(yB - (2 * abs(x + 3) - 1)) == 0 and yB.subs(x, -3) == -1 and yB.subs(x, -2) == 1 and yB.subs(x, -4) == 1 and sp.minimum(yB, x) == -1))
# Example C
res.append(("ExC", sp.solve(sp.Eq(A * abs(1 + 1) - 2, 4), A) == [3] and (3 * abs(x + 1) - 2).subs(x, -3) == 4))
# Example D
res.append(("ExD", set(sp.solve(sp.Eq(abs(x - 3) - 1, 2), x)) == {0, 6} and sp.solve(sp.Eq(abs(x - 3) - 1, -2), x) == []))
# Practice
ya = 3 * abs(x + 2) - 9
res.append(("(a)", ya.subs(x, -2) == -9 and slope_right(ya, -2) == 3 and ya.subs(x, 0) == -3 and set(sp.solve(ya, x)) == {1, -5} and sp.minimum(ya, x) == -9))
yb = abs(-4 * x + 12) + 2
res.append(("(b)", sp.simplify(yb - (4 * abs(x - 3) + 2)) == 0 and yb.subs(x, 4) == 6 and yb.subs(x, 3) == 2 and sp.minimum(yb, x) == 2 and slope_right(yb, 3) == 4))
res.append(("(c)", sp.solve(sp.Eq(A * abs(0 - 3) + 1, -5), A) == [-2] and sp.Rational(-5 - 1, 0 - 3) == 2))
res.append(("(d)", sp.solve(sp.Eq(A * abs(2 + 4), 9), A) == [sp.Rational(3, 2)]))
res.append(("(e)", set(sp.solve(sp.Eq(abs(x + 1), 4), x)) == {3, -5}))
yf = -abs(x - 2) + 5
res.append(("(f)", sp.solve(sp.Eq(yf, 7), x) == [] and sp.solve(sp.Eq(yf, 5), x) == [2] and set(sp.solve(sp.Eq(yf, 1), x)) == {6, -2}))
res.append(("(g)", set(sp.solve(sp.Eq(2 * abs(x - 1) - 3, 5), x)) == {5, -3}))
d = 2 * abs(x - 5) + 1
res.append(("(h)", sp.minimum(d, x) == 1 and d.subs(x, 5) == 1 and slope_right(d, 5) == 2 and set(sp.solve(sp.Eq(d, 7), x)) == {2, 8}))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
