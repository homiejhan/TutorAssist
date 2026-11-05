#!/usr/bin/env python3
"""A1.3.2 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import oo, Interval, S, Rational as Q

x, m, n, s, k, t, y, a, mo = sp.symbols("x m n s k t y a mo", real=True)


def sol(ineq, v):
    return sp.solveset(ineq, v, S.Reals)


checks = []
# Key / gold box: 2<6 times -1 -> -2 > -6
checks.append(("gold -2 > -6", -2 > -6))
# Example A: 9 - 4x <= 29 -> x >= -5
checks.append(("ExA x>=-5", sol(9 - 4 * x <= 29, x) == Interval(-5, oo)))
checks.append(("ExA endpoint equal", 9 - 4 * (-5) == 29))
checks.append(("ExA x=0 true", 9 - 0 <= 29))
# Example B: -2(3m-4)+5m > 14 -> m < -6
checks.append(("ExB m<-6", sol(-2 * (3 * m - 4) + 5 * m > 14, m) == Interval.open(-oo, -6)))
checks.append(("ExB endpoint", -2 * (3 * (-6) - 4) + 5 * (-6) == 14))
checks.append(("ExB m=-7 gives 15", -2 * (3 * (-7) - 4) + 5 * (-7) == 15))
checks.append(("ExB distribute", sp.expand(-2 * (3 * m - 4)) == -6 * m + 8))
# Example C: n/3 + 3/4 <= 5/6 -> n <= 1/4; LCD 12 -> 4n + 9 <= 10
checks.append(("ExC n<=1/4", sol(n / 3 + Q(3, 4) <= Q(5, 6), n) == Interval(-oo, Q(1, 4))))
checks.append(("ExC LCD form", sp.simplify(12 * (n / 3 + Q(3, 4)) - (4 * n + 9)) == 0 and 12 * Q(5, 6) == 10))
checks.append(("ExC endpoint", Q(1, 4) / 3 + Q(3, 4) == Q(5, 6)))
checks.append(("ExC n=0", Q(3, 4) <= Q(5, 6) and Q(3, 4) == Q(9, 12)))
# Example D: (84+91+78+s)/4 >= 85 -> s >= 87
checks.append(("ExD sum 253", 84 + 91 + 78 == 253))
checks.append(("ExD s>=87", sol((84 + 91 + 78 + s) / 4 >= 85, s) == Interval(87, oo)))
checks.append(("ExD check 90 -> 85.75", (253 + 90) / 4 == 85.75))
# Watch out: -8 <= 2x -> x >= -4
checks.append(("watch -8<=2x", sol(-8 <= 2 * x, x) == Interval(-4, oo)))
# Practice
checks.append(("(a) k>5", sol(5 * k + 7 > 32, k) == Interval.open(5, oo)))
checks.append(("(a) checks", 5 * 5 + 7 == 32 and 5 * 6 + 7 == 37))
checks.append(("(b) t<=7", sol(12 - 3 * t >= -9, t) == Interval(-oo, 7)))
checks.append(("(b) checks", 12 - 21 == -9))
checks.append(("(c) x<5", sol(4 * (x - 3) + 2 * x < 18, x) == Interval.open(-oo, 5)))
checks.append(("(c) checks", 4 * (5 - 3) + 10 == 18))
checks.append(("(d) y<=-2", sol(-3 * (2 * y + 1) - 4 * y >= 17, y) == Interval(-oo, -2)))
checks.append(("(d) checks", -3 * (2 * (-2) + 1) - 4 * (-2) == 17 and -3 * (2 * (-3) + 1) - 4 * (-3) == 27))
checks.append(("(e) a<=2", sol(Q(2, 3) * a - Q(1, 2) <= Q(5, 6), a) == Interval(-oo, 2)))
checks.append(("(e) LCD form", 6 * Q(2, 3) == 4 and 6 * Q(1, 2) == 3 and 6 * Q(5, 6) == 5))
checks.append(("(e) endpoint", Q(2, 3) * 2 - Q(1, 2) == Q(5, 6)))
# (f) 45 + 22m <= 300 -> m <= 255/22; whole months -> 11
sf = sol(45 + 22 * mo <= 300, mo)
checks.append(("(f) m<=255/22", sf == Interval(-oo, Q(255, 22))))
checks.append(("(f) 255/22 ~ 11.6", abs(float(Q(255, 22)) - 11.59) < 0.01))
checks.append(("(f) 11 months 287, 12 months 309", 45 + 22 * 11 == 287 and 45 + 22 * 12 == 309))
# (g) (72+85+79+s)/4 >= 80 -> s >= 84
checks.append(("(g) sum 236", 72 + 85 + 79 == 236))
checks.append(("(g) s>=84", sol((72 + 85 + 79 + s) / 4 >= 80, s) == Interval(84, oo)))
checks.append(("(g) s=90 -> 81.5", (236 + 90) / 4 == 81.5))
# property wording checked against Holt-A1 §2-3 p. 113 (pdf 191); solve-and-check style against Holt-A1 §2-4 Example 3 (p. 122)

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
