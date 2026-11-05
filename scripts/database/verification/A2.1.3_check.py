"""A2.1.3 check — translations y = f(x - h) + k. Rules checked against Blakely-ACA §9.4
(vertical/horizontal translation boxes): f(x)+k up, f(x-h) right."""
import sympy as sp
x = sp.symbols('x', real=True)
res = []
# Example A
gA = lambda t: abs(t - 3) + 2
res.append(("ExA", gA(3) == 2 and gA(5) == 4 and gA(1) == 4 and min(gA(sp.Rational(k, 4)) for k in range(-40, 60)) == 2))
# Example B
f = {-2: 5, -1: 2, 0: 0, 1: 3, 2: 1}
g = {t - 1: v - 3 for t, v in f.items()}
res.append(("ExB table", g == {-3: 2, -2: -1, -1: -3, 0: 0, 1: -2}))
res.append(("ExB check", f[0 + 1] - 3 == g[0] and f[-3 + 1] - 3 == g[-3]))
# Example C
cC = lambda t: sp.sqrt(t + 2) + 1
res.append(("ExC", cC(-2) == 1 and cC(2) == 3 and cC(4 - 2) == 2 + 1))
# Practice
res.append(("(a)", sp.expand((x + 4)**2 - 1).subs(x, -4) == -1 and all(((t + 4)**2 - 1) >= -1 for t in range(-20, 20))))
res.append(("(b)", sp.cbrt(10 - 2) + 5 == 7))
res.append(("(c)", abs(-6 + 6) - 2 == -2 and min(abs(t + 6) - 2 for t in range(-30, 30)) == -2))
res.append(("(d)", (sp.Rational(3, 2) - sp.Rational(3, 2))**3 + 4 == 4))
fe = {-1: 4, 0: 1, 1: -2, 2: 1, 3: 6}
ge = {t + 2: v + 1 for t, v in fe.items()}
res.append(("(e)", ge == {1: 5, 2: 2, 3: -1, 4: 2, 5: 7} and fe[3 - 2] + 1 == ge[3]))
ff = lambda t: sp.sqrt(t - 3) - 1
res.append(("(f)", ff(3) == -1 and ff(7) == 1 and ff(4 + 3) == 2 - 1))
gg = 1 / (x + 1) + 3
res.append(("(g)", sp.limit(gg, x, sp.oo) == 3 and sp.limit(gg, x, -1, '+') == sp.oo and sp.solve(sp.denom(sp.together(gg)), x) == [-1]))
d = sp.Function('d')
d2 = d(x - sp.Rational(3, 2)) + 10
res.append(("(h)", d2.subs(x, sp.Rational(3, 2)) == d(0) + 10))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
