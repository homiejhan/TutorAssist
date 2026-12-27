"""CA.11.2 checks: every derivative recomputed by sympy directly from y (no logs) and
compared with the lesson's answer (symbolic simplify or numeric at sample points)."""
import sympy as sp

x = sp.symbols('x', positive=True)
xr = sp.symbols('xr', real=True)

def same(expr1, expr2, var=x, pts=(1.3, 2.1, 3.7, 5.2)):
    return all(abs(complex(expr1.subs(var, p).evalf()) - complex(expr2.subs(var, p).evalf())) < 1e-9 for p in pts)

res = []
# Example A
y = x**3 * sp.sqrt(2*x + 1) / (x**2 + 4)**2
ans = y * (3/x + 1/(2*x + 1) - 4*x/(x**2 + 4))
res.append(("A", same(sp.diff(y, x), ans) and sp.nsimplify(sp.diff(y, x).subs(x, 1)) == sp.Rational(38, 375)*sp.sqrt(3)
            and abs(float(38*sp.sqrt(3)/375) - 0.1755) < 5e-5 and sp.Rational(3)+sp.Rational(1,3)-sp.Rational(4,5) == sp.Rational(38,15)))
# Example B
y = x**sp.sin(x)
ans = x**sp.sin(x) * (sp.cos(x)*sp.log(x) + sp.sin(x)/x)
res.append(("B", same(sp.diff(y, x), ans) and sp.simplify(sp.diff(y, x).subs(x, sp.pi/2) - 1) == 0))
# Example C
y = (x**2 + 1)**x
d1 = sp.diff(y, x).subs(x, 1)
res.append(("C", sp.simplify(d1 - (2 + 2*sp.log(2))) == 0 and abs(float(d1) - 3.386) < 5e-4
            and abs(float((y.subs(x, 1.001) - y.subs(x, 0.999))/0.002) - 3.386) < 1e-3))
# Example D (real x, includes negative y)
y = (xr - 1)**2 * (xr + 3)**5 / (xr**2 + 1)
ans = y * (2/(xr - 1) + 5/(xr + 3) - 2*xr/(xr**2 + 1))
dD = sp.diff(y, xr)
res.append(("D", same(dD, ans, xr, (-4, -3.5, 0.5, 2.2)) and y.subs(xr, -4) == sp.Rational(-25, 17)
            and (sp.Rational(-2,5) - 5 + sp.Rational(8,17)) == sp.Rational(-419,85)
            and dD.subs(xr, -4) == sp.Rational(2095, 289) and abs(2095/289 - 7.249) < 5e-4))
# (a)
y = sp.cbrt(x**2 + 1) * (2*x - 3)**4
ans = y * (2*x/(3*(x**2 + 1)) + 8/(2*x - 3))
res.append(("(a)", same(sp.diff(y, x), ans, pts=(1.6, 2, 3, 4.5))))
# (b)
y = (x + 2)**5 / ((3*x - 1)**2 * sp.sqrt(x))
ans = y * (5/(x + 2) - 6/(3*x - 1) - 1/(2*x))
res.append(("(b)", same(sp.diff(y, x), ans, pts=(0.5, 1, 2.5, 4))))
# (c)
y = x**(x**2)
res.append(("(c)", same(sp.diff(y, x), x**(x**2 + 1)*(2*sp.log(x) + 1), pts=(0.4, 1.2, 1.9))
            and same(sp.diff(y, x), x**(x**2)*(2*x*sp.log(x) + x), pts=(0.4, 1.2, 1.9))))
# (d)
y = sp.log(x)**x
res.append(("(d)", same(sp.diff(y, x), y*(sp.log(sp.log(x)) + 1/sp.log(x)), pts=(1.5, 2.7, 6))))
# (e)
y = sp.cos(x)**x
res.append(("(e)", same(sp.diff(y, x), y*(sp.log(sp.cos(x)) - x*sp.tan(x)), pts=(0.2, 0.7, 1.3))))
# (f)
y = x**(1/x)
dy = sp.diff(y, x)
crit = sp.solve(sp.simplify(dy / y), x)
res.append(("(f)", same(dy, y*(1 - sp.log(x))/x**2) and crit == [sp.E] and abs(float(sp.E**(1/sp.E)) - 1.445) < 5e-4))
# (g)
f = (x**2 + 1)**(2*x)
fp1 = sp.diff(f, x).subs(x, 1)
res.append(("(g)", f.subs(x, 1) == 4 and sp.simplify(fp1 - (8 + 8*sp.log(2))) == 0 and abs(float(fp1) - 13.545) < 5e-4))
# (h)
res.append(("(h)", sp.simplify(sp.diff(x**sp.E, x) - sp.E*x**(sp.E - 1)) == 0 and sp.diff(sp.exp(x), x) == sp.exp(x)
            and sp.diff(sp.E**sp.E, x) == 0 and same(sp.diff(x**x, x), x**x*(sp.log(x) + 1))))
for n, ok in res:
    print(n, ok)
