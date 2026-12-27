"""CA.11.7 checks: every growth comparison recomputed as sympy.limit of the ratio, plus
the crossing points and table values quoted in the lesson."""
import math
import sympy as sp

x = sp.symbols('x', positive=True)
L = lambda e: sp.limit(e, x, sp.oo)
res = []
# gold box / Example A
c1, c2 = float(sp.nsolve(2**x - x**3, x, 1.4)), float(sp.nsolve(2**x - x**3, x, 9.9))
res.append(("A", L(2**x / x**3) == sp.oo and round(c1, 2) == 1.37 and round(c2, 2) == 9.94
            and 2**12 == 4096 and 12**3 == 1728 and abs(9.94**3 - 982) < 1 and abs(2**9.94 - 982) < 1
            and all(2**t < t**3 for t in (2, 5, 9)) and all(2**t > t**3 for t in (10, 11, 20))))
# Example B
k1, k2 = float(sp.nsolve(sp.log(x) - x**sp.Rational(1, 4), x, 5)), float(sp.nsolve(sp.log(x) - x**sp.Rational(1, 4), x, 5000))
res.append(("B", L(sp.log(x) / x**sp.Rational(1, 4)) == 0 and round(k1, 1) == 4.2 and round(k2) == 5504
            and round(math.log(1000), 2) == 6.91 and round(1000**0.25, 2) == 5.62
            and round(math.log(1e8) / 100, 3) == 0.184 and round(math.log(1e16) / 1e4, 4) == 0.0037))
# Example C
f = sp.sqrt(9*x**2 + 4*x); g = 2*x + 5
v = math.sqrt(9e12 + 4e6) / 2000005
res.append(("C", L(f/x) == 3 and L(g/x) == 2 and L(f/g) == sp.Rational(3, 2) and round(math.sqrt(9e12 + 4e6), 2) == 3000000.67
            and round(v, 6) == 1.499997))
# Example D: order 5ln x, sqrt x, x ln x, x^2, e^x, 3^x, x^x
order = [sp.log(x**5), sp.sqrt(x), x*sp.log(x), x**2, sp.exp(x), 3**x, x**x]
res.append(("D", all(L(order[i] / order[i+1]) == 0 for i in range(len(order) - 1))))
# Mistakes box
res.append(("mistakes", L(5*x**2 / x**2) == 5 and L(sp.exp(x/2) / sp.exp(x)) == 0 and L(2**x / 3**x) == 0
            and sp.simplify((sp.log(x)/sp.log(7)) / (sp.log(x)/sp.log(2)) - sp.log(2)/sp.log(7)) == 0 and L(x**5 / sp.exp(x)) == 0))
# Practice
res.append(("(a)", L(x**100 / sp.Rational(101, 100)**x) == 0))
res.append(("(b)", L(sp.log(x) / sp.cbrt(x)) == 0))
res.append(("(c)", L((x**2 + 5*x) / (x - 3)**2) == 1))
res.append(("(d)", sp.simplify((sp.log(x)/sp.log(3)) / (sp.log(x)/sp.log(10)) - sp.log(10)/sp.log(3)) == 0
            and round(math.log(10)/math.log(3), 3) == 2.096))
res.append(("(e)", L(sp.sqrt(x**4 + x) / x**2) == 1))
res.append(("(f)", L(sp.exp(x/2) / sp.exp(x)) == 0))
order = [sp.log(x)/sp.log(2), sp.log(x)**2, sp.cbrt(x), x**3, 2**x, sp.exp(x), x**x]
res.append(("(g)", all(L(order[i] / order[i+1]) == 0 for i in range(len(order) - 1))
            and sp.simplify(sp.diff(6*sp.log(x), x) / sp.diff(x**sp.Rational(1, 3), x) - 18/x**sp.Rational(1, 3)) == 0))
res.append(("(h)", L(50*x*sp.log(x, 2) / x**2) == 0 and round(50*100*math.log2(100)) == 33219
            and round(50*1000*math.log2(1000)) == 498289 and round(math.log2(100), 3) == 6.644 and round(math.log2(1000), 3) == 9.966))
for n, ok in res:
    print(n, ok)
