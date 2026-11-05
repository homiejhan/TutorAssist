"""A2.1.4 check — reflections, vertical/horizontal stretches. Rules checked against
Blakely-ACA §9.4 (reflection and dilation boxes) and Stewart-PC §2.6 p.206 (f(cx):
x-coordinates multiplied by 1/c)."""
import sympy as sp
from fractions import Fraction as F
x = sp.symbols('x', real=True)
res = []
# Example A
res.append(("ExA", -sp.sqrt(4) == -2 and sp.sqrt(-(-4)) == 2 and sp.sqrt(-x).subs(x, 1).is_real is False))
# Example B table
tb = {t: abs(t) for t in [-3, -1, 0, 1, 3]}
res.append(("ExB", [3 * v for v in tb.values()] == [9, 3, 0, 3, 9] and [F(v, 3) for v in tb.values()] == [1, F(1, 3), 0, F(1, 3), 1]))
# Example C: f piecewise; g(x)=f(2x), h(x)=f(x/2)
f = lambda t: (2 * t + 4) if -2 <= t <= 0 else (4 - t) if 0 < t <= 4 else None
g = lambda t: f(2 * t)
h = lambda t: f(F(t, 2))
res.append(("ExC g", g(-1) == 0 and g(0) == 4 and g(2) == 0))
res.append(("ExC g pieces", all(g(t) == (4 * t + 4) for t in [F(k, 4) for k in range(-4, 1)]) and all(g(t) == 4 - 2 * t for t in [F(k, 4) for k in range(1, 9)])))
res.append(("ExC h pieces", all(h(t) == t + 4 for t in [F(k, 2) for k in range(-8, 1)]) and all(h(t) == 4 - F(t, 2) for t in [F(k, 2) for k in range(1, 17)])))
res.append(("ExC check", g(2) == 0 and h(8) == 0 and g(0) == h(0) == 4))
# Example D
res.append(("ExD", -sp.Rational(1, 2) * 2**3 == -4))
# Practice
res.append(("(a)", -(2**3) == -8))
# (b) y = sqrt(-4x): domain, and parent point (4, 2) -> (x/b, y) with b = -4 gives (-1, 2)
res.append(("(b)", sp.solve_univariate_inequality(-4 * x >= 0, x, relational=False) == sp.Interval(-sp.oo, 0)
            and F(4, -4) == -1 and sp.sqrt(-4 * (-1)) == 2 and sp.sqrt(4) == 2))
# Example B graph: y = 3|x| and |x|/3 pass through the table points
res.append(("ExB graph", all(3 * abs(t) == v for t, v in zip([-3, -1, 0, 1, 3], [9, 3, 0, 3, 9]))))
res.append(("(c)", 4 * sp.sqrt(9) == 12))
res.append(("(d)", sp.simplify(abs(x / 4) - abs(x) / 4) == 0 and F(1, 4) * abs(4) == 1 and abs(F(16, 4)) == 4))
fe = {-2: 3, -1: 5, 0: -1, 1: 0, 2: 4}
ge = {t: -v for t, v in fe.items()}
he = {t: fe[-t] for t in fe}
res.append(("(e)", list(ge.values()) == [-3, -5, 1, 0, -4] and list(he.values()) == [4, 0, -1, 5, 3]))
pe = {t: 2 * v for t, v in fe.items()}
qe = {F(t, 2): fe[t] for t in fe}
res.append(("(f)", list(pe.values()) == [6, 10, -2, 0, 8] and [qe[k] for k in [-1, F(-1, 2), 0, F(1, 2), 1]] == [3, 5, -1, 0, 4]))
a = sp.symbols('a')
res.append(("(g)", sp.solve(sp.Eq(a * 2**2, -2), a) == [sp.Rational(-1, 2)]))
S = sp.Function('S')
res.append(("(h)", (S(2 * x)).subs(x, 5) == S(10) and (sp.Rational(3, 2) * S(x)).subs(x, 1) == sp.Rational(3, 2) * S(1)))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
