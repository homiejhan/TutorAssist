"""A2.7.3 Asymptotes and Holes — recompute domain exclusions, holes, vertical and horizontal asymptotes by sympy."""
import sympy as sp
x, t = sp.symbols('x t')
res = []

def features(num, den, var=x):
    """Return (excluded, holes, vas, ha) computed independently: excluded = zeros of den;
    holes = excluded values where the limit exists; vas = excluded values where it doesn't;
    ha = limit at infinity if finite else None."""
    excluded = sorted(sp.solve(den, var))
    holes, vas = [], []
    r = num / den
    for a in excluded:
        L = sp.limit(r, var, a)
        if L.is_finite:
            holes.append((a, L))
        else:
            vas.append(a)
    ha = sp.limit(r, var, sp.oo)
    ha = ha if ha.is_finite else None
    return excluded, holes, vas, ha

# Example A
ex, ho, va, ha = features(x + 4, x**2 - 2*x - 15)
res.append(("ExA", ex == [-3, 5] and ho == [] and va == [-3, 5] and ha == 0))
rA = (x + 4) / (x**2 - 2*x - 15)
res.append(("ExA check vals", round(float(rA.subs(x, 100)), 4) == 0.0106 and round(float(rA.subs(x, 4.9)), 1) == -11.3 and round(float(rA.subs(x, 5.1)), 1) == 11.2))
# Example B
ex, ho, va, ha = features(2*x**2 - 8, x**2 - x - 6)
res.append(("ExB", ex == [-2, 3] and ho == [(-2, sp.Rational(8, 5))] and va == [3] and ha == 2))
fB = (2*x**2 - 8) / (x**2 - x - 6)
res.append(("ExB simplified", sp.simplify(sp.cancel(fB) - 2*(x - 2)/(x - 3)) == 0))
res.append(("ExB check vals", round(float(fB.subs(x, -1.99)), 3) == 1.599 and round(float(fB.subs(x, -2.01)), 3) == 1.601 and round(float(fB.subs(x, 1000)), 3) == 2.002))
res.append(("ExB f(1000) fraction", fB.subs(x, 1000) == sp.Rational(1999992, 998994)))
# Example C
ex, ho, va, ha = features(x**3 - 1, x**2 + 2*x - 3)
res.append(("ExC", ex == [-3, 1] and ho == [(1, sp.Rational(3, 4))] and va == [-3] and ha is None))
gC = (x**3 - 1) / (x**2 + 2*x - 3)
res.append(("ExC simplified", sp.simplify(sp.cancel(gC) - (x**2 + x + 1)/(x + 3)) == 0 and round(float(gC.subs(x, 1.001)), 4) == 0.7506))
# Example D: 4x(x-3)/((x-2)(x-3))
num, den = 4*x*(x - 3), (x - 2)*(x - 3)
ex, ho, va, ha = features(num, den)
res.append(("ExD", ho == [(3, 12)] and va == [2] and ha == 4 and sp.expand(num) == 4*x**2 - 12*x and sp.expand(den) == x**2 - 5*x + 6))
# (a)
res.append(("(a)", sorted(sp.solve(x**2 - 9, x)) == [-3, 3]))
# (b)
ex, ho, va, ha = features(3*x + 1, x - 4)
res.append(("(b)", ho == [] and va == [4] and ha == 3))
# (c)
ex, ho, va, ha = features(5*x - 2, x**2 + 2*x - 8)
res.append(("(c)", ho == [] and va == [-4, 2] and ha == 0))
# (d)
ex, ho, va, ha = features(x**2 - 4*x, x**2 - 16)
res.append(("(d)", ex == [-4, 4] and ho == [(4, sp.Rational(1, 2))] and va == [-4] and ha == 1))
# (e)
ex, ho, va, ha = features(2*x**2 + 6*x, x + 3)
res.append(("(e)", ho == [(-3, -6)] and va == [] and ha is None and sp.cancel((2*x**2 + 6*x)/(x + 3)) == 2*x))
# (f)
ex, ho, va, ha = features(4*x**2 - 1, 2*x**2 + 5*x - 3)
res.append(("(f)", ex == [-3, sp.Rational(1, 2)] and ho == [(sp.Rational(1, 2), sp.Rational(4, 7))] and va == [-3] and ha == 2))
# (g): (x-1)/((x+2)(x-5)(x-1))
ex, ho, va, ha = features(x - 1, (x + 2)*(x - 5)*(x - 1))
res.append(("(g)", va == [-2, 5] and [h[0] for h in ho] == [1] and ha == 0))
# (h)
N = (1200*t + 300) / (t + 3)
res.append(("(h)", N.subs(t, 0) == 100 and sp.solve(t + 3, t) == [-3] and sp.limit(N, t, sp.oo) == 1200))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
