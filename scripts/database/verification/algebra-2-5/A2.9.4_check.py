"""A2.9.4 Finite geometric series — recompute every sum by brute-force addition, means by root-taking, annuities term by term."""
from fractions import Fraction as Fr
from decimal import Decimal, getcontext
import sympy as sp
getcontext().prec = 30
res = []
geo = lambda a1, r, N: [a1 * r**k for k in range(N)]

# Example A
res.append(("ExA", sum(geo(3, 2, 8)) == 765 and geo(3, 2, 8)[-1] == 384))
# Example B
res.append(("ExB1", sum(geo(Fr(48), Fr(1, 2), 6)) == Fr(189, 2)))
res.append(("ExB2", sum(2 * (-3)**k for k in range(0, 6)) == -364))
# Example C: r^4 = 16
r = sp.symbols('r')
rr = sp.symbols('rr', real=True)
res.append(("ExC", set(sp.solve(sp.Eq(2*rr**4, 32), rr)) == {-2, 2}))
res.append(("ExC means", geo(2, 2, 5) == [2, 4, 8, 16, 32] and geo(2, -2, 5) == [2, -4, 8, -16, 32]))
# Example D: annuity 500 at 4% for 10 years
D = sum(Decimal(500) * Decimal('1.04')**k for k in range(10))
res.append(("ExD", round(D, 2) == Decimal('6003.05') and round(Decimal('1.04')**10, 6) == Decimal('1.480244') and round((Decimal('1.04')**10 - 1) / Decimal('0.04'), 5) == Decimal('12.00611')))
# (a)
res.append(("(a)", sum(geo(2, 3, 7)) == 2186))
# (b)
s = sum(geo(Fr(100), Fr(1, 2), 10))
res.append(("(b)", s == Fr(25575, 128) and round(float(s), 2) == 199.80))
# (c)
res.append(("(c)", sum(4 * 3**(k - 1) for k in range(1, 6)) == 484 and sum((-2)**k for k in range(1, 7)) == 42))
# (d)
res.append(("(d)", sp.solve(sp.Eq(3*rr**3, 192), rr) == [4] and geo(3, 4, 4) == [3, 12, 48, 192]))
# (e)
res.append(("(e)", set(sp.solve(sp.Eq(r**2, 144), r)) == {-12, 12} and Fr(16, 9) == (Fr(4, 3))**2))
# (f)
n = sp.symbols('n', positive=True, integer=True)
res.append(("(f)", sum(geo(4, 3, 7)) == 4372 and sum(geo(4, 3, 6)) != 4372 and 3**7 == 2187))
# (g) ball
heights = [10 * Fr(3, 5)**k for k in range(1, 5)]
total = 10 + 2 * sum(heights)
res.append(("(g)", heights == [6, Fr(18, 5), Fr(54, 25), Fr(162, 125)] and total == Fr(36112, 1000) and sum(heights) == Fr(13056, 1000)))
# (h) annuity 1200 at 3% for 8 years
H = sum(Decimal(1200) * Decimal('1.03')**k for k in range(8))
res.append(("(h)", round(H, 2) == Decimal('10670.80') and round(Decimal('1.03')**8 - 1, 6) == Decimal('0.266770') and round((Decimal('1.03')**8 - 1)/Decimal('0.03'), 5) == Decimal('8.89234')))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
