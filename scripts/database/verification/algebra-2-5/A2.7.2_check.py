"""A2.7.2 Graphing Reciprocal Functions — recompute asymptotes, intercepts, key points and rewrites from the rules."""
import sympy as sp
x, n = sp.symbols('x n')
res = []

def family(a, h, k):
    return a / (x - h) + k

def asym(expr):
    """vertical asymptote(s) from denominator zeros; horizontal from limit."""
    num, den = sp.fraction(sp.together(expr))
    va = sp.solve(den, x)
    ha = sp.limit(expr, x, sp.oo)
    return va, ha

# Example A: y = 2/(x+3) - 1
fA = family(2, -3, -1)
va, ha = asym(fA)
res.append(("ExA asym", va == [-3] and ha == -1))
res.append(("ExA pts", all(fA.subs(x, p) == q for p, q in [(-2, 1), (-4, -3), (-1, 0), (-5, -2)])))
res.append(("ExA ints", fA.subs(x, 0) == sp.Rational(-1, 3) and sp.solve(fA, x) == [-1]))
# Example B: y = -3/(x+2) + 1
fB = family(-3, -2, 1)
va, ha = asym(fB)
res.append(("ExB asym", va == [-2] and ha == 1))
res.append(("ExB pts", fB.subs(x, -1) == -2 and fB.subs(x, -3) == 4))
res.append(("ExB ints", fB.subs(x, 0) == sp.Rational(-1, 2) and sp.solve(fB, x) == [1]))
res.append(("ExB limit right of -2", sp.limit(fB, x, -2, '+') == -sp.oo))
# Example C: s = (3x-7)/(x-2) = 3 - 1/(x-2)
s = (3*x - 7) / (x - 2)
res.append(("ExC rewrite", sp.simplify(s - (3 - 1/(x - 2))) == 0))
va, ha = asym(s)
res.append(("ExC asym", va == [2] and ha == 3))
res.append(("ExC ints", s.subs(x, 0) == sp.Rational(7, 2) and sp.solve(s, x) == [sp.Rational(7, 3)]))
res.append(("ExC pts", s.subs(x, 3) == 2 and s.subs(x, 1) == 4 and s.subs(x, 0) == sp.Rational(7, 2)))
# Example D: asymptotes x=-1, y=2 through (0,5) -> a = 3
a = sp.symbols('a')
aD = sp.solve(sp.Eq((a/(x + 1) + 2).subs(x, 0), 5), a)
res.append(("ExD a=3", aD == [3]))
# (a) reflected parent -1/x (parent facts: Stewart-PC p. 301-302): domain/range x≠0, y≠0; y→+∞ as x→0⁻; y→0 (from above) as x→-∞
fa = -1/x
res.append(("(a) limits", sp.limit(fa, x, 0, '-') == sp.oo and sp.limit(fa, x, -sp.oo) == 0 and fa.subs(x, -100) > 0
            and sp.solve(fa, x) == [] and sp.calculus.util.function_range(fa, x, sp.Interval.open(-sp.oo, 0)) == sp.Interval.open(0, sp.oo)))
# (b) y = 4/(x-1)
fb = family(4, 1, 0)
va, ha = asym(fb)
res.append(("(b)", va == [1] and ha == 0 and fb.subs(x, 2) == 4 and fb.subs(x, 0) == -4 and fb.subs(x, 3) == 2 and fb.subs(x, -1) == -2 and sp.solve(fb, x) == []))
# (c) y = 1/(x+2) + 3
fc = family(1, -2, 3)
va, ha = asym(fc)
res.append(("(c)", va == [-2] and ha == 3 and fc.subs(x, -1) == 4 and fc.subs(x, -3) == 2 and fc.subs(x, 0) == sp.Rational(7, 2) and sp.solve(fc, x) == [sp.Rational(-7, 3)]))
# (d) y = -2/(x-4) - 1
fd = family(-2, 4, -1)
va, ha = asym(fd)
res.append(("(d)", va == [4] and ha == -1 and fd.subs(x, 5) == -3 and fd.subs(x, 3) == 1 and fd.subs(x, 0) == sp.Rational(-1, 2) and sp.solve(fd, x) == [2]))
# (e) (2x+9)/(x+4) = 1/(x+4) + 2
fe = (2*x + 9) / (x + 4)
res.append(("(e)", sp.simplify(fe - (1/(x + 4) + 2)) == 0 and asym(fe) == ([-4], 2)))
# (f) (4x-3)/(2x+2) = (-7/2)/(x+1) + 2
ff = (4*x - 3) / (2*x + 2)
res.append(("(f)", sp.simplify(ff - (sp.Rational(-7, 2)/(x + 1) + 2)) == 0 and asym(ff) == ([-1], 2)))
# (g) asymptotes x=3, y=-2 through (5,0)
ag = sp.solve(sp.Eq((a/(x - 3) - 2).subs(x, 5), 0), a)
res.append(("(g) a=4", ag == [4]))
# (h) C(n) = (120+15n)/n = 120/n + 15 ; C = 25 -> n = 12
C = (120 + 15*n) / n
res.append(("(h)", sp.simplify(C - (120/n + 15)) == 0 and sp.limit(C, n, sp.oo) == 15 and sp.solve(sp.Eq(C, 25), n) == [12]))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
