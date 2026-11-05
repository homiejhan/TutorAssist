"""PC.2.4 checks: every inequality solved independently with sympy's solve_univariate_inequality."""
import sympy as sp
from sympy import Interval as I, Union as U, oo, FiniteSet as FS

x = sp.symbols('x', real=True)

def sol(ineq):
    return sp.solve_univariate_inequality(ineq, x, relational=False)

out = []
# Example A
out.append(("A factor x^3-3x^2-4x+12 = (x-3)(x-2)(x+2)", sp.factor(x**3 - 3*x**2 - 4*x + 12) == (x - 3)*(x - 2)*(x + 2)))
out.append(("A x^3-3x^2 >= 4x-12 -> [-2,2] u [3,oo)", sol(x**3 - 3*x**2 >= 4*x - 12) == U(I(-2, 2), I(3, oo))))
f = (x - 3)*(x - 2)*(x + 2)
out.append(("A test values f(-3)=-30, f(0)=12, f(2.5)<0, f(4)=12", f.subs(x, -3) == -30 and f.subs(x, 0) == 12
            and f.subs(x, sp.Rational(5, 2)) < 0 and f.subs(x, 4) == 12))
out.append(("A f(2.5) = -1.125", f.subs(x, sp.Rational(5, 2)) == sp.Rational(-9, 8)))
# Example B
g = (x - 1)**2*(x + 4)*(x - 5)
out.append(("B (x-1)^2(x+4)(x-5) < 0 -> (-4,1) u (1,5)", sol(g < 0) == U(I.open(-4, 1), I.open(1, 5))))
out.append(("B test values g(-5)>0, g(0)<0, g(2)<0, g(6)>0", g.subs(x, -5) > 0 and g.subs(x, 0) < 0 and g.subs(x, 2) < 0 and g.subs(x, 6) > 0))
out.append(("B g(-5)=360, g(0)=-20, g(2)=-18, g(6)=250", [g.subs(x, k) for k in (-5, 0, 2, 6)] == [360, -20, -18, 250]))
out.append(("B with <= the solution is [-4,5]", sol(g <= 0) == I(-4, 5)))
# Example C
out.append(("C (2x-1)/(x+2) <= 1 -> (-2,3]", sol((2*x - 1)/(x + 2) <= 1) == I.Lopen(-2, 3)))
out.append(("C simplify to (x-3)/(x+2)", sp.simplify((2*x - 1)/(x + 2) - 1 - (x - 3)/(x + 2)) == 0))
h = (x - 3)/(x + 2)
out.append(("C test values h(-3)=6, h(0)=-3/2, h(4)=1/6", h.subs(x, -3) == 6 and h.subs(x, 0) == sp.Rational(-3, 2) and h.subs(x, 4) == sp.Rational(1, 6)))
out.append(("C wrong method (multiply) gives x <= 3, which wrongly includes x=-3", sol(2*x - 1 <= x + 2) == I(-oo, 3)
            and ((2*x - 1)/(x + 2)).subs(x, -3) == 7))

# Practice
out.append(("(a) (-3,1) u (4,oo)", sol((x + 3)*(x - 1)*(x - 4) > 0) == U(I.open(-3, 1), I.open(4, oo))))
out.append(("(b) x^3 <= 9x -> (-oo,-3] u [0,3]", sol(x**3 <= 9*x) == U(I(-oo, -3), I(0, 3))))
out.append(("(c) x^4-5x^2+4 < 0 -> (-2,-1) u (1,2)", sol(x**4 - 5*x**2 + 4 < 0) == U(I.open(-2, -1), I.open(1, 2))))
out.append(("(d) (x+1)^2(x-4)^3 >= 0 -> {-1} u [4,oo)", sol((x + 1)**2*(x - 4)**3 >= 0) == U(FS(-1), I(4, oo))))
out.append(("(e) (x+5)/(x-2) > 0 -> (-oo,-5) u (2,oo)", sol((x + 5)/(x - 2) > 0) == U(I.open(-oo, -5), I.open(2, oo))))
out.append(("(f) (x+1)/(x-3) >= 2 -> (3,7]", sol((x + 1)/(x - 3) >= 2) == I.Lopen(3, 7)))
out.append(("(f) simplify to (7-x)/(x-3)", sp.simplify((x + 1)/(x - 3) - 2 - (7 - x)/(x - 3)) == 0))
out.append(("(g) (x^2-9)/(x^2-4x) <= 0 -> [-3,0) u [3,4)", sol((x**2 - 9)/(x**2 - 4*x) <= 0) == U(I.Ropen(-3, 0), I.Ropen(3, 4))))
gg = (x**2 - 9)/(x**2 - 4*x)
out.append(("(g) signs +,-,+,-,+ at -4,-1,1,3.5,5", [sp.sign(gg.subs(x, t)) for t in (-4, -1, 1, sp.Rational(7, 2), 5)] == [1, -1, 1, -1, 1]))
t = x
C = 20*t/(t**2 + 16)
sC = sp.solve_univariate_inequality(C >= 2, x, relational=False).intersect(I(0, oo))
out.append(("(h) C >= 2 -> [2, 8] hours", sC == I(2, 8)))
out.append(("(h) C(2) = 2, C(8) = 2, C(4) = 2.5", C.subs(t, 2) == 2 and C.subs(t, 8) == 2 and C.subs(t, 4) == sp.Rational(5, 2)))

for name, ok in out:
    print(ok, name)
