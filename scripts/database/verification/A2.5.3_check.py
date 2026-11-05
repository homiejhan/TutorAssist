"""A2.5.3 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, sqrt, expand, simplify, S, oo, Interval, Union, solveset, Reals, Rational, Eq
x = symbols('x', real=True)
res = []
def same(e1, e2): return simplify(e1 - e2) == 0
# Example A
f = x**2 - 3*x; g = 2*x + 5
res.append(("A f+g", same(f + g, x**2 - x + 5)))
res.append(("A f-g", same(f - g, x**2 - 5*x - 5)))
res.append(("A fg", expand(f*g) == 2*x**3 - x**2 - 15*x))
res.append(("A (f-g)(-2)=9", (f - g).subs(x, -2) == 9))
res.append(("A (fg)(1)=-14", (f*g).subs(x, 1) == -14))
# Example B
f = sqrt(x + 3); g = 1/(x - 1)
res.append(("B f/g = (x-1)sqrt(x+3)", same(f/g, (x - 1)*sqrt(x + 3))))
res.append(("B (f+g)(6)=16/5", (f + g).subs(x, 6) == Rational(16, 5)))
res.append(("B (f/g)(6)=15", (f/g).subs(x, 6) == 15))
res.append(("B (g/f)(6)=1/15", (g/f).subs(x, 6) == Rational(1, 15)))
res.append(("B dom f: x>=-3", solveset(x + 3 >= 0, x, Reals) == Interval(-3, oo)))
res.append(("B f(-3)=0 so g/f excludes -3", f.subs(x, -3) == 0))
# Example C table
T = {-1: (4, 2), 0: (1, 3), 1: (0, 0), 2: (1, -1), 3: (4, 5)}
res.append(("C (f+g)(2)=0", T[2][0] + T[2][1] == 0))
res.append(("C (fg)(-1)=8", T[-1][0]*T[-1][1] == 8))
res.append(("C (g-f)(3)=1", T[3][1] - T[3][0] == 1))
res.append(("C (f/g)(1) undefined", T[1][1] == 0))
res.append(("C table f = (x-1)^2", all((k - 1)**2 == v[0] for k, v in T.items())))
# Example D
f = x - 1; g = -x + 3
res.append(("D f(1)=0,g(1)=2 sum 2", f.subs(x, 1) == 0 and g.subs(x, 1) == 2))
res.append(("D cross at (2,1), product 1", f.subs(x, 2) == 1 and g.subs(x, 2) == 1))
res.append(("D g(3)=0, f(3)=2", g.subs(x, 3) == 0 and f.subs(x, 3) == 2))
res.append(("D f+g = 2", same(f + g, 2)))
res.append(("D f(-1)=-2, g(-1)=4", f.subs(x, -1) == -2 and g.subs(x, -1) == 4))
res.append(("CM f(g(2)) = f(1) = 0", f.subs(x, g.subs(x, 2)) == 0))
# Practice
f = 3*x - 2; g = x**2 + 1
res.append(("4a f+g = x^2+3x-1, at -1 = -3", same(f + g, x**2 + 3*x - 1) and (f + g).subs(x, -1) == -3))
res.append(("4b g-f = x^2-3x+3, at 2 = 1", same(g - f, x**2 - 3*x + 3) and (g - f).subs(x, 2) == 1))
res.append(("4c fg = 3x^3-2x^2+3x-2, at 2 = 20", expand(f*g) == 3*x**3 - 2*x**2 + 3*x - 2 and (f*g).subs(x, 2) == 20))
res.append(("4d g never zero", solveset(Eq(g, 0), x, Reals).is_empty))
h = sqrt(x - 2); k = x - 4
res.append(("4e dom h: [2,inf)", solveset(x - 2 >= 0, x, Reals) == Interval(2, oo)))
res.append(("4e k(4)=0", k.subs(x, 4) == 0))
res.append(("4f h(2)=0 so k/h domain (2,inf)", h.subs(x, 2) == 0))
P = {0: (5, -2), 1: (2, 0), 2: (-1, 3), 3: (0, 4)}
res.append(("4g (p+q)(2)=2", P[2][0] + P[2][1] == 2))
res.append(("4g (pq)(0)=-10", P[0][0]*P[0][1] == -10))
res.append(("4g (q-p)(3)=4", P[3][1] - P[3][0] == 4))
res.append(("4g (p/q)(1) undefined", P[1][1] == 0))
R = 18*x; C = 7*x + 330
Pf = R - C
res.append(("4h P = 11x-330", same(Pf, 11*x - 330)))
res.append(("4h P(50)=220", Pf.subs(x, 50) == 220))
res.append(("4h break-even 30", solveset(Eq(Pf, 0), x, Reals) == {30}))
res.append(("4h R(30)=C(30)=540", R.subs(x, 30) == 540 and C.subs(x, 30) == 540))
# Definitions / domain rule checked against Blakely-ACA §9.6 "Operations on Functions" box and Stewart-PC §2.7 "Algebra of Functions" (domain A∩B, g(x)≠0)
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
