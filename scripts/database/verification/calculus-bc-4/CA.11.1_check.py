"""Checks for CA.11.1 (epsilon-delta). Each delta is recomputed from the problem
statement, then the claim 'if 0<|x-a|<delta then |f(x)-L|<eps' is tested on a dense
sample for several eps (and 'largest delta' claims are tested by showing delta+tiny fails)."""
import numpy as np
import sympy as sp

x = sp.symbols('x', real=True)

def works(f, a, L, delta, eps, side=0, n=200001):
    # side 0: two-sided; +1 right only
    t = np.linspace(-1, 1, n)[1:-1] * delta
    t = t[t != 0]
    if side == 1:
        t = t[t > 0]
    xs = a + t
    return bool(np.all(np.abs(f(xs) - L) < eps))

def largest(f, a, L, delta, eps):
    # delta works, but a slightly larger delta fails
    return works(f, a, L, delta * (1 - 1e-9), eps) and not works(f, a, L, delta * 1.01, eps)

res = []
# Example A: sqrt near 9, eps 0.5 -> 6.25..12.25, delta = 2.75
lo, hi = sp.solve(sp.sqrt(x) - 2.5, x)[0], sp.solve(sp.sqrt(x) - 3.5, x)[0]
dA = min(9 - lo, hi - 9)
res.append(("A delta", abs(dA - 2.75) < 1e-12 and largest(np.sqrt, 9, 3, 2.75, 0.5)))
res.append(("A check 11.75", abs(np.sqrt(11.75) - 3.428) < 1e-3 and np.sqrt(6.1) < 2.5))
# Example B: 5-2x -> 7 at -1, delta = eps/2
fB = lambda t: 5 - 2 * t
res.append(("B", all(works(fB, -1, 7, e / 2, e) for e in [1, .1, .01, 1e-4]) and abs(fB(-1.004) - 7) < .01))
# Example C: x^2+2x -> 3 at 1, delta=min(1,eps/5)
fC = lambda t: t**2 + 2 * t
res.append(("C", all(works(fC, 1, 3, min(1, e / 5), e) for e in [100, 10, 1, .1, .001])
            and abs(fC(1.02) - 3.0804) < 1e-12 and abs(fC(0.98) - 2.9204) < 1e-12))
# Example D: 3/(x-2)^2 > M when 0<|x-2|<sqrt(3/M)
def infworks(f, a, M, d):
    t = np.linspace(-1, 1, 200001)[1:-1] * d
    t = t[t != 0]
    return bool(np.all(f(a + t) > M))
fD = lambda t: 3 / (t - 2)**2
res.append(("D", all(infworks(fD, 2, M, np.sqrt(3 / M)) for M in [1, 300, 1e6]) and abs(np.sqrt(3 / 300) - 0.1) < 1e-12
            and abs(fD(2.05) - 1200) < 1e-6))
# (a)
fa = lambda t: 2 * t + 3
res.append(("(a)", largest(fa, 4, 11, 0.005, 0.01)))
# (b)
db = sp.sqrt(5) - 2
res.append(("(b)", sp.simplify(min(2 - sp.sqrt(3), sp.sqrt(5) - 2) - db) == 0 and largest(lambda t: t**2, 2, 4, float(db), 1)
            and abs(float(db) - 0.236) < 5e-4 and abs(float(2 - sp.sqrt(3)) - 0.268) < 5e-4))
# (c)
res.append(("(c)", all(works(lambda t: 7 - 3 * t, 2, 1, e / 3, e) for e in [1, .1, .001])
            and sp.expand(sp.Abs(7 - 3 * x - 1)) is not None))
# (d)
res.append(("(d)", all(works(lambda t: t / 3 - 1, 6, 1, 3 * e, e) for e in [1, .1, .001])))
# (e) x^2-x -> 2, |x+1|<4 when |x-2|<1
res.append(("(e)", sp.factor(x**2 - x - 2) == (x - 2) * (x + 1)
            and all(works(lambda t: t**2 - t, 2, 2, min(1, e / 4), e) for e in [50, 5, 1, .01])))
# (f) sqrt(3x) -> 0 as x->0+, delta = eps^2/3
res.append(("(f)", all(works(lambda t: np.sqrt(3 * t), 0, 0, e**2 / 3 * (1 - 1e-9), e, side=1) for e in [2, .5, .01])))
# (g) 2/(x+1)^2
res.append(("(g)", all(infworks(lambda t: 2 / (t + 1)**2, -1, M, np.sqrt(2 / M)) for M in [1, 50, 1e5])))
# (h) s^2 within 1 of 100
dh = min(10 - np.sqrt(99), np.sqrt(101) - 10)
res.append(("(h)", abs(dh - (np.sqrt(101) - 10)) < 1e-15 and abs(dh - 0.0499) < 5e-5
            and abs(np.sqrt(99) - 9.94987) < 1e-5 and abs(np.sqrt(101) - 10.04988) < 1e-5
            and abs((10 - np.sqrt(99)) - 0.05013) < 1e-5 and largest(lambda t: t**2, 10, 100, dh, 1)))
for name, ok in res:
    print(name, ok)
