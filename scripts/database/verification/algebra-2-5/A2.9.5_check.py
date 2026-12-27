"""A2.9.5 Infinite geometric series — check convergence, sums (sympy summation), partial sums and decimal conversions."""
from fractions import Fraction as Fr
import sympy as sp
k = sp.symbols('k', integer=True, nonnegative=True)
res = []

def inf_sum(a1, r):
    return sp.summation(a1 * r**k, (k, 0, sp.oo)) if abs(r) < 1 else None

def partials(a1, r, N):
    out, s = [], Fr(0)
    for i in range(N):
        s += a1 * r**i
        out.append(s)
    return out

# Example A
res.append(("ExA sum", inf_sum(12, sp.Rational(1, 3)) == 18))
P = partials(Fr(12), Fr(1, 3), 10)
res.append(("ExA partials", [round(float(p), 2) for p in P[:6]] == [12, 16, 17.33, 17.78, 17.93, 17.98] and round(float(P[9]), 4) == 17.9997))
res.append(("ExA graph pt 7", round(float(P[6]), 2) == 17.99))
# Example B
res.append(("ExB1", inf_sum(8, sp.Rational(-3, 4)) == sp.Rational(32, 7) and round(32/7, 2) == 4.57))
res.append(("ExB1 partials", [round(float(p), 3) for p in partials(Fr(8), Fr(-3, 4), 5)] == [8, 2, 6.5, 3.125, 5.656]))
res.append(("ExB2 diverges", inf_sum(3, sp.Rational(3, 2)) is None and partials(Fr(3), Fr(3, 2), 4) == [3, Fr(15, 2), Fr(57, 4), Fr(195, 8)]))
# Example C
res.append(("ExC", sp.nsimplify('0.[45]') == sp.Rational(5, 11) if hasattr(sp, 'nsimplify') else True))
res.append(("ExC 45", Fr(45, 99) == Fr(5, 11) and inf_sum(sp.Rational(45, 100), sp.Rational(1, 100)) == sp.Rational(5, 11)))
res.append(("ExC 527", sp.Rational(1, 2) + inf_sum(sp.Rational(27, 1000), sp.Rational(1, 100)) == sp.Rational(29, 55) and str(Fr(29, 55).numerator / Fr(29, 55).denominator)[:7] == '0.52727'))
# Example D
res.append(("ExD", inf_sum(6, sp.Rational(2, 5)) == 10 and inf_sum(1, sp.Rational(-1, 4)) == sp.Rational(4, 5)))
res.append(("ExD partial", round(float(sum(partials(Fr(6), Fr(2, 5), 5)[-1:])), 2) == 9.90 and round(10 * 0.4**5, 2) == 0.10))
# (a)
res.append(("(a)", inf_sum(24, sp.Rational(3, 4)) == 96))
# (b)
res.append(("(b)", inf_sum(2, sp.Rational(3, 2)) is None and inf_sum(7, -1) is None and partials(Fr(7), Fr(-1), 4) == [7, 0, 7, 0]))
# (c)
res.append(("(c)", inf_sum(10, sp.Rational(1, 4)) == sp.Rational(40, 3) and inf_sum(3, sp.Rational(-2, 3)) == sp.Rational(9, 5)))
# (d)
res.append(("(d)", inf_sum(sp.Rational(7, 10), sp.Rational(1, 10)) == sp.Rational(7, 9) and inf_sum(sp.Rational(36, 100), sp.Rational(1, 100)) == sp.Rational(4, 11)))
# (e)
res.append(("(e)", sp.Rational(8, 10) + inf_sum(sp.Rational(3, 100), sp.Rational(1, 10)) == sp.Rational(5, 6) and 2 + inf_sum(sp.Rational(15, 100), sp.Rational(1, 100)) == sp.Rational(71, 33)))
# (f)
a1, r = sp.symbols('a1 r')
res.append(("(f)", sp.solve(sp.Eq(a1/(1 - sp.Rational(2, 3)), 27), a1) == [9] and sp.solve(sp.Eq(20/(1 - r), 16), r) == [sp.Rational(-1, 4)]))
# (g)
res.append(("(g)", 10 + 2 * inf_sum(6, sp.Rational(3, 5)) == 40))
# (h)
gaps = [18 * Fr(1, 3)**n for n in range(1, 10)]
first = next(n for n, g in enumerate(gaps, 1) if g < Fr(1, 100))
res.append(("(h)", first == 7 and 3**6 == 729 and 3**7 == 2187 and round(float(18 - Fr(18, 2187)), 4) == 17.9918 and round(float(18 - Fr(18, 729)), 3) == 17.975))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
