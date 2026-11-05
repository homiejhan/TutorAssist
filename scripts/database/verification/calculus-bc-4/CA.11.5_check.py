"""CA.11.5 checks: Newton iterates recomputed; final roots compared with sympy nsolve
(an independent root finder) and with substitution."""
import math
import sympy as sp

X = sp.symbols('x')

def newton(f, fp, x, n=8):
    out = [x]
    for _ in range(n):
        x = x - f(x) / fp(x)
        out.append(x)
    return out

r6 = lambda v: round(v, 6)
res = []
# Example A
it = newton(lambda x: x*x - 5, lambda x: 2*x, 2.0, 5)
res.append(("A", it[1] == 2.25 and round(it[2], 7) == 2.2361111 and round(it[3], 7) == 2.2360680 and round(it[4], 7) == 2.2360680
            and r6(it[4]) == r6(math.sqrt(5)) == 2.236068 and round(2.236068**2, 7) == 5.0000001))
# Example B
f = lambda x: math.exp(x) + x - 3
fp = lambda x: math.exp(x) + 1
it = newton(f, fp, 1.0, 6)
table = [(1, 0.718282, 3.718282), (0.806824, 0.047605, 3.240781), (0.792135, 0.000241, 3.208106), (0.792060, 0.000000, 3.207940)]
ok = all(r6(it[k]) == table[k][0] and r6(f(it[k])) == table[k][1] and r6(fp(it[k])) == table[k][2] for k in range(4))
root = float(sp.nsolve(sp.exp(X) + X - 3, X, 0.5))
res.append(("B", ok and f(0) == -2 and f(1) > 0 and r6(it[3]) == r6(it[4]) == r6(root) == 0.792060
            and r6(math.exp(0.792060)) == 2.207940 and r6(3 - 0.792060) == 2.207940))
# Example C
it = newton(lambda x: x**3 - 5*x, lambda x: 3*x*x - 5, 1.0, 4)
it2 = newton(lambda x: x**3 - 5*x, lambda x: 3*x*x - 5, 2.0, 6)
res.append(("C", it == [1.0, -1.0, 1.0, -1.0, 1.0] and abs(3*(5/3) - 5) < 1e-12 and round(math.sqrt(5/3), 2) == 1.29
            and r6(it2[1]) == 2.285714 and r6(it2[2]) == 2.237640 and r6(it2[3]) == 2.236070 and r6(it2[4]) == 2.236068
            and sorted(sp.solve(X**3 - 5*X, X), key=float) == [-sp.sqrt(5), 0, sp.sqrt(5)]))
# (a)
it = newton(lambda x: x**3 - 2*x - 20, lambda x: 3*x*x - 2, 3.0, 2)
res.append(("(a)", abs(it[1] - 2.96) < 1e-12 and abs(2.96**3 - 5.92 - 20 - 0.014336) < 1e-9 and abs(3*2.96**2 - 2 - 24.2848) < 1e-9
            and r6(it[2]) == 2.959410))
# (b)
it = newton(lambda x: x**3 - 10, lambda x: 3*x*x, 2.0, 6)
alt = [2.0]
for _ in range(4):
    alt.append((2*alt[-1] + 10/alt[-1]**2)/3)
res.append(("(b)", [r6(v) for v in it[1:5]] == [2.166667, 2.154504, 2.154435, 2.154435] and r6(10**(1/3)) == 2.154435
            and all(abs(a - b) < 1e-12 for a, b in zip(alt, it))))
# (c)
it = newton(lambda x: x**4 - x - 3, lambda x: 4*x**3 - 1, 1.5, 6)
res.append(("(c)", abs(it[1] - 1.455) < 1e-12 and [r6(v) for v in it[2:5]] == [1.452633, 1.452627, 1.452627]
            and r6(float(sp.nsolve(X**4 - X - 3, X, 1.4))) == 1.452627))
# (d)
it = newton(lambda x: math.sin(x) - x/2, lambda x: math.cos(x) - 0.5, 2.0, 6)
res.append(("(d)", [r6(v) for v in it[1:5]] == [1.900996, 1.895512, 1.895494, 1.895494]
            and r6(float(sp.nsolve(sp.sin(X) - X/2, X, 1.9))) == 1.895494))
# (e)
it = newton(lambda x: x**3 - 3*x + 5, lambda x: 3*x*x - 3, -2.0, 6)
res.append(("(e)", 3*1**2 - 3 == 0 and [r6(v) for v in it[1:6]] == [-2.333333, -2.280556, -2.279020, -2.279019, -2.279019]
            and r6(float(sp.nsolve(X**3 - 3*X + 5, X, -2.3))) == -2.279019))
# (f)
t = sp.symbols('t', positive=True)
step = sp.simplify(t - t**sp.Rational(1, 3) / sp.diff(t**sp.Rational(1, 3), t))
res.append(("(f)", sp.simplify(step + 2*t) == 0))
# (g)
it = newton(lambda x: x**3 - x, lambda x: 3*x*x - 1, 0.5, 3)
res.append(("(g)", it[1] == -1.0 and it[2] == -1.0 and it[3] == -1.0))
# (h)
h = sp.symbols('h')
cap = sp.pi*h**2*(3 - h)/3
res.append(("(h) model", sp.expand(sp.solve(sp.Eq(cap, sp.Rational(6, 10)*sp.Rational(4, 3)*sp.pi), h)[0]) is not None
            and sp.expand(3*(cap/sp.pi - sp.Rational(8, 10))) == sp.expand(-(h**3 - 3*h**2 + sp.Rational(24, 10)))))
f = lambda x: x**3 - 3*x*x + 2.4
it = newton(f, lambda x: 3*x*x - 6*x, 1.0, 4)
res.append(("(h)", r6(it[1]) == 1.133333 and r6(it[2]) == 1.134138 and r6(it[3]) == 1.134138 and round(it[3], 4) == 1.1341
            and abs(f(1.134138)) < 5e-5 and 0 < it[3] < 2
            and round(float(sp.nsolve(h**3 - 3*h**2 + sp.Rational(24, 10), h, 1.1)), 4) == 1.1341))
for n, ok in res:
    print(n, ok)
