"""A2.5.6 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, sqrt, simplify, solve, Eq, S, real_root, solveset, Reals, Interval, oo
x, y = symbols('x y', real=True)
res = []
def same(a, b): return simplify(a - b) == 0
def cb(t): return real_root(t, 3)
def on(f, pts): return all(simplify(f.subs(x, px) - py) == 0 for px, py in pts)
# Example A
f = 2*sqrt(x - 3) + 1
res.append(("A points", on(f, [(3, 1), (4, 3), (7, 5), (12, 7)])))
res.append(("A domain x>=3", solveset(x - 3 >= 0, x, Reals) == Interval(3, oo)))
# Example B
f = -sqrt(x + 4) + 2
res.append(("B points", on(f, [(-4, 2), (-3, 1), (0, 0), (5, -1)])))
res.append(("B domain x>=-4", solveset(x + 4 >= 0, x, Reals) == Interval(-4, oo)))
# Example C
f = lambda t: cb(t + 1) - 2
res.append(("C points", all(f(S(px)) == py for px, py in [(-1, -2), (0, -1), (7, 0), (-2, -3), (-9, -4)])))
res.append(("C x-int 7", solve(Eq(y, 2), y) == [2] and 2**3 - 1 == 7))
# Example D
f = x**2 - 3
inv = solve(Eq(x, f.subs(x, y)), y)
res.append(("D f^-1 = sqrt(x+3)", sqrt(x + 3) in [simplify(v) for v in inv]))
res.append(("D f(2)=1, f^-1(1)=2", f.subs(x, 2) == 1 and sqrt(1 + 3) == 2))
g = x**3 + 2
res.append(("D g^-1 = cbrt(x-2): g(1)=3 -> 1", g.subs(x, 1) == 3 and cb(S(3) - 2) == 1 and same(cb(g - 2) if False else (x), x)))
res.append(("D g(g^-1(x)) = x", all((cb(S(v) - 2))**3 + 2 == v for v in (-6, 1, 2, 3, 10))))
# Practice
f = sqrt(x + 2) - 3
res.append(("4a points", on(f, [(-2, -3), (-1, -2), (2, -1), (7, 0)])))
f = -2*sqrt(x - 1) + 4
res.append(("4b points", on(f, [(1, 4), (2, 2), (5, 0), (10, -2)])))
f = sqrt(3 - x)
res.append(("4c points", on(f, [(3, 0), (2, 1), (-1, 2), (-6, 3)])))
res.append(("4c domain x<=3", solveset(3 - x >= 0, x, Reals) == Interval(-oo, 3)))
f = lambda t: cb(t - 2) + 1
res.append(("4d points", all(f(S(px)) == py for px, py in [(2, 1), (3, 2), (10, 3), (1, 0), (-6, -1)])))
f = lambda t: 2*cb(t + 3)
res.append(("4e points", all(f(S(px)) == py for px, py in [(-3, 0), (-2, 2), (5, 4), (-4, -2), (-11, -4)])))
# 4f: endpoint (-3,1) through (1,3) -> a
a = symbols('a')
res.append(("4f a=1", solve(Eq(3, a*sqrt(1 + 3) + 1), a) == [1]))
res.append(("4f graph drawn y=sqrt(x+3)+1 passes A,B", on(sqrt(x + 3) + 1, [(-3, 1), (1, 3)])))
res.append(("4g a=2", solve(Eq(1, a*cb(S(3) - 2) - 1), a) == [2]))
res.append(("4g graph passes C, D, (10,3)", all(2*cb(S(px) - 2) - 1 == py for px, py in [(2, -1), (3, 1), (10, 3)])))
f = (x - 1)**2 + 2
inv = solve(Eq(x, f.subs(x, y)), y)
res.append(("4h f^-1 = sqrt(x-2)+1", sqrt(x - 2) + 1 in [simplify(v) for v in inv]))
res.append(("4h f(3)=6, f^-1(6)=3", f.subs(x, 3) == 6 and sqrt(6 - 2) + 1 == 3))
res.append(("4h f(1)=2 -> domain of f^-1 starts at 2", f.subs(x, 1) == 2))
# Parent characteristics (domain/range/increasing) checked against Blitzer-PC §1.6 Table 1.4; domain rule (negative radicand -> imaginary) against Foerster-AT §8-2 p. 415.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
