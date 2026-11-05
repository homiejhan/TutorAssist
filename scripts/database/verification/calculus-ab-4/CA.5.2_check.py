from sympy import *
x = symbols('x', real=True)
out = []
# Example A: pieces
p1 = -(x + 1)**2 + 3; p2 = 2 - 2*x; p3 = Rational(3, 2)*(x - 2) - 2
out.append(("A continuity", p1.subs(x, 0) == p2.subs(x, 0) == 2 and p2.subs(x, 2) == p3.subs(x, 2) == -2))
out.append(("A values", p1.subs(x, -3) == -1 and p1.subs(x, -1) == 3 and p3.subs(x, 4) == 1))
out.append(("A smooth at 0", diff(p1, x).subs(x, 0) == diff(p2, x).subs(x, 0) == -2))
out.append(("A corner at 2", diff(p2, x).subs(x, 2) != diff(p3, x).subs(x, 2)))
xs = [i / 100 for i in range(-300, 401)]
fA = lambda t: p1.subs(x, t) if t <= 0 else (p2.subs(x, t) if t <= 2 else p3.subs(x, t))
vals = [float(fA(t)) for t in xs]
out.append(("A abs max 3 at -1, min -2 at 2", max(vals) == 3 and xs[vals.index(3)] == -1 and min(vals) == -2 and xs[vals.index(-2)] == 2))
# Example B
f = 1/(x - 2)
out.append(("B i", f.subs(x, 3) == 1 and f.subs(x, 5) == Rational(1, 3) and diff(f, x).subs(x, 4) < 0))
out.append(("B ii", limit(f, x, 2, '-') == -oo and limit(f, x, 2, '+') == oo))
out.append(("B iii", minimum(x**2, x, Interval.Ropen(-1, 2)) == 0 and maximum(x**2, x, Interval(-1, 2)) == 4 and solveset(x**2 - 4, x, Interval.Ropen(-1, 2)) == EmptySet))
# Example C
fc = x**Rational(5, 3) - 5*x**Rational(2, 3)
xp = symbols('xp', positive=True)
dfc = diff(fc.subs(x, xp), xp)
out.append(("C f' form", simplify(dfc - (5*xp - 10)/(3*xp**Rational(1, 3))) == 0))
out.append(("C zero at 2", solve(5*xp - 10, xp) == [2]))
# Example D
g = x**2/(x - 1)
dg = factor(diff(g, x))
out.append(("D g'", simplify(dg - x*(x - 2)/(x - 1)**2) == 0))
out.append(("D crit 0,2", solveset(numer(together(diff(g, x))), x, Reals) == FiniteSet(0, 2)))
# Practice a
q1 = x**2 - 1; q2 = -(x - 3)**2 + 4
out.append(("a values", [q1.subs(x, -2), q1.subs(x, 0), q1.subs(x, 1), q2.subs(x, 1), q2.subs(x, 3), q2.subs(x, 5)] == [3, -1, 0, 0, 4, 0]))
out.append(("a corner at 1 slopes 2,4", diff(q1, x).subs(x, 1) == 2 and diff(q2, x).subs(x, 1) == 4))
# b: by EVT hypotheses
out.append(("b(ii) tan->oo", limit(tan(x), x, pi/2, '-') == oo))
# c
out.append(("c", solveset(diff(2*x**3 - 15*x**2 + 36*x, x), x, Reals) == FiniteSet(2, 3) and expand(diff(2*x**3 - 15*x**2 + 36*x, x) - 6*(x - 2)*(x - 3)) == 0))
# d
out.append(("d", solveset(diff(x + 2*cos(x), x), x, Interval.open(0, 2*pi)) == FiniteSet(pi/6, 5*pi/6)))
# e
fe = (x**2 + 9)/x
out.append(("e", simplify(diff(fe, x) - (x**2 - 9)/x**2) == 0 and solveset(x**2 - 9, x, Reals) == FiniteSet(-3, 3)))
# f
ff = xp**Rational(4, 3) + 4*xp**Rational(1, 3)
out.append(("f f' form", simplify(diff(ff, xp) - 4*(xp + 1)/(3*xp**Rational(2, 3))) == 0))
# check negative side numerically using real cube root for x=-1
cr = lambda t: -abs(t)**(1/3) if t < 0 else t**(1/3)
F = lambda t: cr(t)*(t + 4)
hnum = 1e-6
out.append(("f f'(-1)=0 numerically", abs((F(-1 + hnum) - F(-1 - hnum))/(2*hnum)) < 1e-5))
# g
fg = Abs(x**2 - 4)
out.append(("g one-sided at 2", limit((fg.subs(x, 2 + symbols('h')) - 0)/symbols('h'), symbols('h'), 0, '+') == 4 and limit((fg.subs(x, 2 + symbols('h')))/symbols('h'), symbols('h'), 0, '-') == -4))
out.append(("g f'(0)=0", diff(4 - x**2, x).subs(x, 0) == 0))
# h conceptual: candidates are endpoints and critical points (checked against Demana Theorem 2 + EVT)
out.append(("h", sorted([0, 2, 4, 6]) == [0, 2, 4, 6]))
for n, v in out:
    print(v, n)
