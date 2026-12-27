"""A2.5.5 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, sqrt, simplify, solve, Eq, S, Rational, cbrt, real_root, solveset, Reals, Interval, oo, Abs
x, y = symbols('x y', real=True)
res = []
def same(a, b): return simplify(a - b) == 0
def inverse_of(expr):
    """Solve x = expr(y) for y (returns list)."""
    return solve(Eq(x, expr.subs(x, y)), y)
# Example A
f = 2*x - 4
inv = inverse_of(f)
res.append(("A f^-1 = (x+4)/2", len(inv) == 1 and same(inv[0], (x + 4)/2)))
fi = (x + 4)/2
res.append(("A f(f^-1)=x and f^-1(f)=x", same(f.subs(x, fi), x) and same(fi.subs(x, f), x)))
res.append(("A points (0,-4),(2,0) on f; (-4,0),(0,2) on f^-1", f.subs(x, 0) == -4 and f.subs(x, 2) == 0 and fi.subs(x, -4) == 0 and fi.subs(x, 0) == 2))
res.append(("A f^-1 = 0.5x+2", same(fi, 0.5*x + 2)))
# Example B
f = x**2 + 1
inv = inverse_of(f)
res.append(("B inverse relation ±sqrt(x-1)", set(map(simplify, inv)) == {sqrt(x - 1), -sqrt(x - 1)}))
res.append(("B f(2)=f(-2)=5", f.subs(x, 2) == 5 and f.subs(x, -2) == 5))
res.append(("B f(f^-1(x)) = x for x>=1", same((sqrt(x - 1))**2 + 1, x)))
res.append(("B f^-1(5)=2", sqrt(5 - 1) == 2))
# Example C
f = (2*x + 1)/(x - 3)
inv = inverse_of(f)
res.append(("C f^-1 = (3x+1)/(x-2)", len(inv) == 1 and same(inv[0], (3*x + 1)/(x - 2))))
res.append(("C f=2 impossible", solve(Eq(f, 2), x) == []))
res.append(("C f(4)=9, f^-1(9)=4", f.subs(x, 4) == 9 and ((3*x + 1)/(x - 2)).subs(x, 9) == 4))
# Example D
f = x**3 + 2
g = cbrt(x) - 2; h = cbrt(x - 2)
res.append(("D f(g(8)) = 2 != 8", f.subs(x, g.subs(x, 8)) == 2))
xp = symbols('xp', positive=True)
res.append(("D f(h(x)) = x", same(f.subs(x, h), x)))
res.append(("D h(f(x)) = x (real cube root)", same(real_root(f - 2, 3), x) or all(real_root((v**3 + 2) - 2, 3) == v for v in (-2, -1, 0, 1, 3))))
res.append(("D f(1)=3, h(3)=1, g(3)≈-0.56", f.subs(x, 1) == 3 and h.subs(x, 3) == 1 and abs(float(g.subs(x, 3)) + 0.56) < 0.01))
# CM: 1/f vs f^-1 fine; g(f(-3)) = 3 for sqrt/x^2
res.append(("CM sqrt((-3)^2) = 3", sqrt((-3)**2) == 3))
# Practice
f = 3*x + 7; inv = inverse_of(f)
res.append(("4a f^-1=(x-7)/3", same(inv[0], (x - 7)/3) and same(f.subs(x, (x - 7)/3), x)))
f = (x - 2)**3
res.append(("4b f^-1 = cbrt(x)+2 (f(3)=1 -> 3)", f.subs(x, 3) == 1 and (cbrt(x) + 2).subs(x, 1) == 3 and same(f.subs(x, cbrt(x) + 2), x)))
f = 5/(x + 1); inv = inverse_of(f)
res.append(("4c f^-1 = 5/x - 1", same(inv[0], 5/x - 1) and f.subs(x, 4) == 1 and (5/x - 1).subs(x, 1) == 4))
res.append(("4c f never 0", solve(Eq(f, 0), x) == []))
# 4d
res.append(("4d A: x^3-3x = 0 has 3 roots", len(solve(x**3 - 3*x, x)) == 3))
res.append(("4d C: |x-1| = 2 at -1, 3", set(solve(Eq(Abs(x - 1), 2), x)) == {-1, 3}))
res.append(("4d B: cbrt increasing (one-to-one)", all(real_root(a, 3) < real_root(b, 3) for a, b in [(-8, -1), (-1, 0), (0, 1), (1, 8)])))
# 4e
f = x**2 - 4
res.append(("4e f(-3)=5, -sqrt(5+4)=-3", f.subs(x, -3) == 5 and -sqrt(9) == -3))
res.append(("4e f(f^-1(x)) = x", same((-sqrt(x + 4))**2 - 4, x)))
res.append(("4e range of f on x<=0 is [-4,inf): f(0)=-4", f.subs(x, 0) == -4))
# 4f
f = (x - 1)/4; g = 4*x + 1
res.append(("4f(i) inverses", same(f.subs(x, g), x) and same(g.subs(x, f), x)))
p = x**3 - 5; q = cbrt(x) + 5
res.append(("4f(ii) p(q(8)) = 338", p.subs(x, q.subs(x, 8)) == 338))
res.append(("4f(ii) true inverse cbrt(x+5)", same(p.subs(x, cbrt(x + 5)), x)))
# 4g
T = {-3: 7, -1: 3, 0: 1, 2: -3, 4: -7}
Tinv = {v: k for k, v in T.items()}
res.append(("4g one-to-one", len(set(T.values())) == len(T)))
res.append(("4g f^-1(3)=-1, f^-1(-7)=4, f^-1(f(0))=0", Tinv[3] == -1 and Tinv[-7] == 4 and Tinv[T[0]] == 0))
# 4h
F = Rational(9, 5)*x + 32; inv = inverse_of(F)
res.append(("4h F^-1 = 5/9 (x-32)", same(inv[0], Rational(5, 9)*(x - 32))))
res.append(("4h 77F = 25C, F(25)=77", inv[0].subs(x, 77) == 25 and F.subs(x, 25) == 77))
# Definitions: inverse-by-interchange (Foerster §6-12 DEFINITION), 1-1 / HLT / four steps / composition definition / domain-range Fact (Blakely §9.7) — checked against the section text.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
