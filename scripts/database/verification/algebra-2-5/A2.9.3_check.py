"""A2.9.3 Arithmetic series — recompute every sum by brute-force addition and every n/d by solving."""
from fractions import Fraction as Fr
import sympy as sp
n = sp.symbols('n')
res = []
arith = lambda a1, d, N: [a1 + (k - 1)*d for k in range(1, N + 1)]

# Example A
t = arith(5, 4, 40)
res.append(("ExA", t[-1] == 161 and sum(t) == 3320))
# Example B
res.append(("ExB", sum(3*k - 7 for k in range(1, 26)) == 800 and (3*1 - 7, 3*25 - 7) == (-4, 68) and 3*(25*26//2) - 175 == 800))
# Example C: a1 = 11, d = 5, S_n = 1170
sols = sp.solve(sp.Eq(n/2*(22 + 5*(n - 1)), 1170), n)
res.append(("ExC", sorted(sols) == [sp.Rational(-117, 5), 20] and sum(arith(11, 5, 20)) == 1170 and arith(11, 5, 20)[-1] == 106 and 289 + 46800 == 217**2))
# Example D: three means between 8 and 30
d = Fr(30 - 8, 4)
res.append(("ExD", d == Fr(11, 2) and [8 + k*d for k in (1, 2, 3)] == [Fr(27, 2), 19, Fr(49, 2)]))
# (a)
t = arith(2, 5, 30)
res.append(("(a)", t[-1] == 147 and sum(t) == 2235))
# (b)
res.append(("(b)", sum(6 - 2*k for k in range(1, 41)) == -1400 and 6 - 80 == -74))
# (c)
m7 = [k for k in range(101, 300) if k % 7 == 0]
res.append(("(c)", m7[0] == 105 and m7[-1] == 294 and len(m7) == 28 and sum(m7) == 5586))
# (d)
res.append(("(d)", sp.solve(sp.Eq(n/2*(3 + 75), 975), n) == [25] and Fr(75 - 3, 24) == 3 and sum(arith(3, 3, 25)) == 975))
# (e)
res.append(("(e)", Fr(22 - 7, 5) == 3 and arith(7, 3, 6) == [7, 10, 13, 16, 19, 22]))
# (f)
sols = sp.solve(sp.Eq(n/2*(8 + 3*(n - 1)), 650), n)
res.append(("(f)", 20 in sols and sum(arith(4, 3, 20)) == 650 and arith(4, 3, 20)[-1] == 61 and 25 + 15600 == 125**2))
# (g)
terms = [7*k + 3 for k in range(1, 21)]
res.append(("(g)", terms[0] == 10 and terms[1] == 17 and terms[-1] == 143 and sum(terms) == 1530))
# (h)
rows = list(range(24, 9, -1))
res.append(("(h)", len(rows) == 15 and rows[-1] == 10 and sum(rows) == 255))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
