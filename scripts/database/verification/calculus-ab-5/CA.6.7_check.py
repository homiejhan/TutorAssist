from sympy import *
x, t, u = symbols('x t u', real=True)
# f for Examples A-C, from the description
f = Piecewise((t + 2, t <= 0), (2 - 2*t, t <= 1), (-sqrt(4 - (t - 3)**2), t <= 5), (t - 5, True))
fgraph = Piecewise((2 - t/2 - Rational(3, 2)*Abs(t), t <= 1), (-sqrt(4 - (t - 3)**2), t <= 5), (t - 5, True))
print(all(simplify(f.subs(t, s) - fgraph.subs(t, s)) == 0 for s in [-2, -1, 0, Rational(1, 2), 1, 2, 3, 5, 6, 7]))
semi = integrate(-sqrt(4 - u**2), (u, -2, 2))          # area of semicircle below axis, = -2pi
def g(X):
    """g(X) = int_0^X f, exact, by pieces"""
    X = nsimplify(X)
    if X <= 0: return -integrate(t + 2, (t, X, 0))
    val = integrate(2 - 2*t, (t, 0, Min(X, 1)))
    if X > 1:
        val += integrate(-sqrt(4 - u**2), (u, -2, Min(X, 5) - 3))
    if X > 5:
        val += integrate(t - 5, (t, 5, X))
    return simplify(val)
print(simplify(semi + 2*pi) == 0)
print(g(0) == 0, g(1) == 1, g(-2) == -2, simplify(g(5) - (1 - 2*pi)) == 0, simplify(g(7) - (3 - 2*pi)) == 0)
print(abs(float(1 - 2*pi) + 5.28) < 0.005, abs(float(3 - 2*pi) + 3.28) < 0.005)
# Example B: sign of f, extrema
signs = [(s, sign(f.subs(t, s))) for s in [-1.5, -0.5, 0.5, 1.5, 3, 4.5, 5.5, 6.5]]
print([sg for _, sg in signs] == [1, 1, 1, -1, -1, -1, 1, 1])
cands = {-2: g(-2), 1: g(1), 5: g(5), 7: g(7)}
print(max(cands, key=lambda k: float(cands[k])) == 1, min(cands, key=lambda k: float(cands[k])) == 5)
# Example C: direction of f (numerical derivative signs)
fp = lambda s: (f.subs(t, s + 1e-6) - f.subs(t, s - 1e-6)) / 2e-6
print([fp(s) > 0 for s in [-1, 0.5, 1.5, 2.5, 3.5, 4.5, 6]] == [True, False, False, False, True, True, True])
print(abs(fp(6) - 1) < 1e-6)
# graph of g formula used in the [graph] block matches g
gpieces = lambda X: (X**2/2 + 2*X if X <= 0 else 2*X - X**2 if X <= 1 else
                     1 - pi - ((X - 3)/2)*sqrt(4 - (X - 3)**2) - 2*asin((X - 3)/2) if X <= 5 else 1 - 2*pi + (X - 5)**2/2)
print(all(abs(float(gpieces(nsimplify(s))) - float(g(s))) < 1e-9 for s in [-2, -1, 0, 0.5, 1, 2, 3, 4, 4.5, 5, 6, 7]))
# Practice
fP = Piecewise((t, t <= 2), (4 - t, t <= 6), (-2 + (t - 6)/2, True))
fPg = -Rational(5, 2) + Rational(3, 4)*t - Abs(t - 2) + Rational(3, 4)*Abs(t - 6)
print(all(simplify(fP.subs(t, s) - fPg.subs(t, s)) == 0 for s in [0, 1, 2, 3, 4, 5, 6, 7, 8]))
h = lambda X: integrate(fP, (t, 2, X))
print([h(s) for s in [2, 0, 4, 6, 8]] == [0, -2, 2, 0, -3])            # (a)
print(all(fP.subs(t, s) > 0 for s in [0.5, 1, 2, 3, 3.9]) and all(fP.subs(t, s) < 0 for s in [4.1, 5, 6, 7, 8]))  # (b), (c)
c = {0: h(0), 4: h(4), 8: h(8)}
print(max(c, key=c.get) == 4 and c[4] == 2, min(c, key=c.get) == 8 and c[8] == -3)  # (d)
d = lambda s: diff(fP, t).subs(t, s)
print([d(s) for s in [1, 3, 5, 7]] == [1, -1, -1, Rational(1, 2)])        # (e) direction of f
print(fP.subs(t, 5) == -1, d(5) == -1, d(1) == 1)                         # (f)
print(h(6) == 0, fP.subs(t, 6) == -2)                                      # (g)
k = lambda X: integrate(fP, (t, 0, X))
print(all(k(s) - h(s) == 2 for s in [0, 3, 5, 8]))                         # (h)
