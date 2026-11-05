"""CA.11.6 checks: every limit recomputed with sympy.limit straight from the original
expression (no rewriting), plus the numerical checks quoted in the lesson."""
import math
import sympy as sp

x = sp.symbols('x', positive=True)
xr = sp.symbols('xr', real=True)
n = sp.symbols('n', positive=True)
res = []
lim = lambda e, v, p, d='+': sp.limit(e, v, p, d)

res.append(("A", lim(sp.sqrt(x)*sp.log(x), x, 0) == 0 and round(0.01*math.log(1e-4), 3) == -0.092
            and round(1e-4*math.log(1e-8), 4) == -0.0018))
res.append(("B", lim(1/x - 1/(sp.exp(x) - 1), x, 0) == sp.Rational(1, 2)
            and round(1000 - 1/(math.exp(0.001) - 1), 2) == 0.50 and round(1/(math.exp(0.001) - 1), 2) == 999.50))
cval = 1.0003**20000
res.append(("C", lim((1 + 3/x)**(2*x), x, sp.oo, '-') == sp.exp(6) and round(math.exp(6), 1) == 403.4
            and round(cval, 2) == 403.07 and cval < math.exp(6)))
res.append(("D", lim(x**sp.sin(x), x, 0) == 1 and lim((1 + x)**(1/sp.log(x)), x, sp.oo, '-') == sp.E
            and round(0.001**math.sin(0.001), 4) == 0.9931 and round((1 + 1e6)**(1/math.log(1e6)), 5) == 2.71828))
res.append(("(a)", lim(x*sp.log(x)**2, x, 0) == 0))
res.append(("(b)", lim(x*(sp.exp(1/x) - 1), x, sp.oo, '-') == 1))
res.append(("(c)", lim(sp.cot(x) - 1/x, x, 0) == 0
            and sp.simplify(sp.diff(x*sp.cos(x) - sp.sin(x), x) + x*sp.sin(x)) == 0))
res.append(("(d)", lim(sp.sqrt(x**2 + 6*x) - x, x, sp.oo, '-') == 3))
res.append(("(e)", sp.limit((1 - 2*xr)**(1/xr), xr, 0, '+') == sp.exp(-2) and sp.limit((1 - 2*xr)**(1/xr), xr, 0, '-') == sp.exp(-2)
            and round(math.exp(-2), 4) == 0.1353))
res.append(("(f)", lim((sp.exp(x) + x)**(1/x), x, sp.oo, '-') == sp.E))
res.append(("(g)", lim((2*x)**sp.tan(x), x, 0) == 1))
A = 1000*(1 + sp.Rational(5, 100)/n)**(10*n)
res.append(("(h)", sp.simplify(lim(A, n, sp.oo, '-') - 1000*sp.exp(sp.Rational(1, 2))) == 0 and round(1000*math.exp(0.5), 2) == 1648.72))
# "not indeterminate" claims: 0^inf -> 0
res.append(("0^inf", lim(x**(1/x), x, 0) == 0))
for k, ok in res:
    print(k, ok)
