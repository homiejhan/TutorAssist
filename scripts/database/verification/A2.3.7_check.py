"""Independent check for lesson A2.3.7 — sympy solves every inequality from the statement and
compares the solution set with the lesson's interval answer."""
from sympy import symbols, solve_univariate_inequality, Interval, Union, oo, S, sqrt, Rational, EmptySet, FiniteSet, discriminant, Poly, expand, simplify
x, t = symbols('x t', real=True)
def sol(ineq, v=x): return solve_univariate_inequality(ineq, v, relational=False)
# Example A
print("A", sol(x**2 - 2*x - 15 < 0) == Interval.open(-3, 5))
print("A table", (-4-5)*(-4+3) == 9 and (0-5)*(0+3) == -15 and (6-5)*(6+3) == 9)
# Example B
print("B", sol(2*x**2 + 5*x >= 3) == Union(Interval(-oo, -3), Interval(Rational(1,2), oo)))
# Example C
print("C(i)", sol(-x**2 + 4*x - 7 > 0) == EmptySet, discriminant(Poly(-x**2+4*x-7, x)) == -12)
print("C(ii)", sol(x**2 - 6*x + 9 > 0) == Union(Interval.open(-oo, 3), Interval.open(3, oo)))
# Example D boundary facts
f = x**2 - 4*x + 1
print("D vertex (2,-3)", f.subs(x, 2) == -3, "y-int 1", f.subs(x, 0) == 1, "zeros 2±sqrt3", set(__import__('sympy').solve(f, x)) == {2 - sqrt(3), 2 + sqrt(3)})
print("D test pts", (0 >= f.subs(x, 2)) == True, (-2 >= f.subs(x, 0)) == False, (1 >= f.subs(x, 0)) == True)
# gold box
print("gold", sol(-x**2 + 6*x - 5 > 0) == Interval.open(1, 5), sol(x**2 > 4*x) == Union(Interval.open(-oo, 0), Interval.open(4, oo)))
# practice
print("(a)", sol(x**2 - x - 12 < 0) == Interval.open(-3, 4))
print("(b)", sol(x**2 + 3*x - 10 >= 0) == Union(Interval(-oo, -5), Interval(2, oo)))
print("(c)", sol(x**2 + 2*x + 5 < 0) == EmptySet)
print("(d)", sol(x**2 - 6*x + 4 <= 0) == Interval(3 - sqrt(5), 3 + sqrt(5)), abs(float(3-sqrt(5)) - 0.76) < 0.005, abs(float(3+sqrt(5)) - 5.24) < 0.005,
      (9 - 18 + 4) == -5, (4 <= 0) == False)
g = -x**2 + 4
print("(e) vertex/ints", g.subs(x,0) == 4, set(__import__('sympy').solve(g, x)) == {-2, 2}, (0 < g.subs(x,0)) == True, (5 < g.subs(x,0)) == False)
print("(f)", sol(-16*t**2 + 64*t > 48, t) == Interval.open(1, 3), (-16*4 + 128) == 64, (-16 + 64) == 48)
