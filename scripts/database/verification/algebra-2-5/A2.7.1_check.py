"""A2.7.1 Joint and Combined Variation — recompute every example and answer-key value from the problem statement."""
from fractions import Fraction as Fr
import sympy as sp

res = []
# Example A: t = kV/d^2, (1200, 4, 30) -> predict (2000, 5)
k = Fr(30) * 16 / 1200
res.append(("ExA k", k == Fr(2, 5)))
res.append(("ExA t", k * 2000 / 25 == 32))
# Example B: H = k R I^2, (10, 3, 270) -> (15, 4); factor for I doubled, R halved
k = Fr(270, 10 * 9)
res.append(("ExB k", k == 3))
res.append(("ExB H", k * 15 * 16 == 720))
res.append(("ExB factor", Fr(1, 2) * 4 == 2 and k * 5 * 36 == 540))
# Example C: M = k m^(3/4); (16, 560) -> 81; backwards 1750
k = 560 / 16 ** 0.75
res.append(("ExC k", abs(k - 70) < 1e-9))
res.append(("ExC 81kg", abs(k * 81 ** 0.75 - 1890) < 1e-9))
m = (1750 / k) ** (4 / 3)
res.append(("ExC back", round(m, 1) == 73.1 and abs(70 * m ** 0.75 - 1750) < 1e-6))
res.append(("ExC 2^(3/4)", round(2 ** 0.75, 2) == 1.68))
# Example D: table 1,2,4,8 -> 96,12,1.5,0.1875 ; fit k/x^3 ; predict x=10
xs, ys = [1, 2, 4, 8], [96, 12, 1.5, 0.1875]
n = sp.nsimplify(sp.log(ys[0] / ys[1]) / sp.log(2))
res.append(("ExD exponent 3", n == 3))
res.append(("ExD fits all", all(abs(96 / x ** 3 - y) < 1e-12 for x, y in zip(xs, ys))))
res.append(("ExD predict", 96 / 1000 == 0.096))
# (a), (b) conceptual: checked against Foerster p. 443 (combined variation wording) and Blakely p. 467 (joint = kxy)
# (c) z = kxy, (4,3,60) -> (7,2)
k = Fr(60, 12)
res.append(("(c)", k == 5 and k * 7 * 2 == 70))
# (d) w = k x^2 / y, (3,4,18) -> (5,10)
k = Fr(18) * 4 / 9
res.append(("(d)", k == 8 and k * 25 / 10 == 20))
# (e) table 1,2,4,6 -> 3,12,48,108 ; predict x=5
xs, ys = [1, 2, 4, 6], [3, 12, 48, 108]
res.append(("(e) fits kx^2", all(3 * x ** 2 == y for x, y in zip(xs, ys))))
res.append(("(e) predict", 3 * 25 == 75))
# (f) inverse square, d 3 -> 5
res.append(("(f)", Fr(1, 5 ** 2) / Fr(1, 3 ** 2) == Fr(9, 25) and Fr(9, 25) == Fr(36, 100) and 1 / Fr(5, 3) ** 2 == Fr(9, 25)))
# (g) v = k sqrt(lambda), (16, 5) -> 64 ; v = 7.5 -> lambda
k = Fr(5, 4)
res.append(("(g) v64", k * 8 == 10))
res.append(("(g) lambda", (Fr(15, 2) / k) ** 2 == 36))
# (h) R = kL/d^2, (50, 2, 0.75) -> (120, 3); factor both doubled
k = Fr(3, 4) * 4 / 50
res.append(("(h) k", k == Fr(6, 100)))
res.append(("(h) R", k * 120 / 9 == Fr(8, 10)))
res.append(("(h) factor", Fr(2, 4) == Fr(1, 2)))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
