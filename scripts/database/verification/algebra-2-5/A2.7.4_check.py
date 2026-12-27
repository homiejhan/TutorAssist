"""A2.7.4 Graphing Rational Functions — recompute intercepts, asymptotes, holes, sign charts and the answer-key values."""
import sympy as sp
x, t, a = sp.symbols('x t a')
res = []

def feats(num, den):
    r = num / den
    excl = sorted(sp.solve(den, x))
    holes, vas = [], []
    for c in excl:
        L = sp.limit(r, x, c)
        (holes if L.is_finite else vas).append((c, L) if L.is_finite else c)
    simp = sp.cancel(r)
    n2, d2 = sp.fraction(simp)
    xints = sorted(sp.solve(n2, x))
    yint = r.subs(x, 0) if 0 not in excl else None
    ha = sp.limit(r, x, sp.oo)
    ha = ha if ha.is_finite else None
    return dict(excl=excl, holes=holes, vas=vas, xints=xints, yint=yint, ha=ha, simp=simp)

def signs(num, den, tests):
    r = num / den
    return [sp.sign(r.subs(x, v)) for v in tests]

# Example A
F = feats(x - 2, x**2 - x - 6)
res.append(("ExA feats", F['vas'] == [-2, 3] and F['holes'] == [] and F['xints'] == [2] and F['yint'] == sp.Rational(1, 3) and F['ha'] == 0))
res.append(("ExA signs", signs(x - 2, x**2 - x - 6, [-3, 0, 2.5, 4]) == [-1, 1, -1, 1]))
res.append(("ExA f(100)", ((x - 2)/(x**2 - x - 6)).subs(x, 100) == sp.Rational(98, 9894)))
# Example B
G = feats(x**2 - 9, x**2 - 4*x + 3)
res.append(("ExB feats", G['holes'] == [(3, 3)] and G['vas'] == [1] and G['xints'] == [-3] and G['yint'] == -3 and G['ha'] == 1 and sp.simplify(G['simp'] - (x + 3)/(x - 1)) == 0))
res.append(("ExB signs", signs(x + 3, x - 1, [-4, 0, 2]) == [1, -1, 1]))
res.append(("ExB rewrite", sp.simplify(1 + 4/(x - 1) - (x + 3)/(x - 1)) == 0))
res.append(("ExB near hole", round(float(((x + 3)/(x - 1)).subs(x, 2.9)), 1) == 3.1 and round(float(((x + 3)/(x - 1)).subs(x, 3.1)), 1) == 2.9))
# Example C
H = feats(x, x**2 - 4)
res.append(("ExC feats", H['vas'] == [-2, 2] and H['xints'] == [0] and H['yint'] == 0 and H['ha'] == 0))
res.append(("ExC signs", signs(x, x**2 - 4, [-3, -1, 1, 3]) == [-1, 1, -1, 1]))
hC = x / (x**2 - 4)
res.append(("ExC odd + h(10)", sp.simplify(hC.subs(x, -x) + hC) == 0 and hC.subs(x, 10) == sp.Rational(10, 96)))
# (a)
A = feats(x + 1, x - 2)
res.append(("(a)", A['xints'] == [-1] and A['yint'] == sp.Rational(-1, 2) and A['vas'] == [2] and A['ha'] == 1 and signs(x + 1, x - 2, [-2, 0, 3]) == [1, -1, 1]))
# (b)
B = feats(sp.Integer(4), x**2 - 4)
res.append(("(b)", B['xints'] == [] and B['yint'] == -1 and B['vas'] == [-2, 2] and B['ha'] == 0 and signs(sp.Integer(4), x**2 - 4, [-3, 0, 3]) == [1, -1, 1]))
# (c)
C = feats(x**2 - x - 6, x**2 - 1)
res.append(("(c) feats", C['xints'] == [-2, 3] and C['yint'] == 6 and C['vas'] == [-1, 1] and C['ha'] == 1))
res.append(("(c) signs", signs(x**2 - x - 6, x**2 - 1, [-3, -1.5, 0, 2, 4]) == [1, -1, 1, -1, 1]))
res.append(("(c) crossing", sp.solve(sp.Eq((x**2 - x - 6)/(x**2 - 1), 1), x) == [-5]))
# (d)
D = feats(x**2 - 2*x - 3, x - 3)
res.append(("(d)", D['holes'] == [(3, 4)] and D['vas'] == [] and D['simp'] == x + 1))
# (e)
mnum, mden = (x + 4)*(x - 1), (x - 2)*(x + 1)
res.append(("(e)", signs(mnum, mden, [-5, -2, 0, 1.5, 3]) == [1, -1, 1, -1, 1]))
# (f): a(x-1)/((x+1)(x-2)) with y-int 1/2
fa = sp.solve(sp.Eq((a*(x - 1)/((x + 1)*(x - 2))).subs(x, 0), sp.Rational(1, 2)), a)
res.append(("(f) a=1", fa == [1] and sp.expand((x + 1)*(x - 2)) == x**2 - x - 2))
# (g): y = 2x/(x-3): VA 3, HA 2, through (1,-1)
gg = 2*x/(x - 3)
res.append(("(g)", feats(2*x, x - 3)['vas'] == [3] and sp.limit(gg, x, sp.oo) == 2 and gg.subs(x, 1) == -1 and gg.subs(x, 0) == 0))
# (h)
c = 30*t/(t**2 + 9)
res.append(("(h) values", c.subs(t, 1) == 3 and c.subs(t, 3) == 5 and c.subs(t, 9) == 3))
res.append(("(h) asym + times", sp.limit(c, t, sp.oo) == 0 and sorted(sp.solve(sp.Eq(c, 3), t)) == [1, 9]))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
