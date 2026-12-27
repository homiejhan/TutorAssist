#!/usr/bin/env python3
"""A1.3.3 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import oo, Interval, S, Rational as Q, EmptySet

x, y, m, n, k, p, w, t, h, q, d = sp.symbols("x y m n k p w t h q d", real=True)


def sol(ineq, v):
    return sp.solveset(ineq, v, S.Reals)


checks = []
# gold box: x < 3x + 8 -> x > -4 both ways
checks.append(("gold x>-4", sol(x < 3 * x + 8, x) == Interval.open(-4, oo)))
checks.append(("gold -2x<8 same", sol(-2 * x < 8, x) == Interval.open(-4, oo)))
# Example A: 2y + 7 > 5y - 8 -> y < 5
checks.append(("ExA y<5", sol(2 * y + 7 > 5 * y - 8, y) == Interval.open(-oo, 5)))
checks.append(("ExA endpoint 17=17", 2 * 5 + 7 == 17 and 5 * 5 - 8 == 17))
checks.append(("ExA y=0", 7 > -8))
# Example B: 5(x-2) >= 1.5x - 3 -> x >= 2
checks.append(("ExB x>=2", sol(5 * (x - 2) >= Q(3, 2) * x - 3, x) == Interval(2, oo)))
checks.append(("ExB endpoint 0=0", 5 * (2 - 2) == 0 and 1.5 * 2 - 3 == 0))
checks.append(("ExB x=4: 10>=3", 5 * (4 - 2) == 10 and 1.5 * 4 - 3 == 3))
# Example C: 30 + 12m < 18m -> m > 5
checks.append(("ExC m>5", sol(30 + 12 * m < 18 * m, m) == Interval.open(5, oo)))
checks.append(("ExC m=5 90=90, m=6 102<108", 30 + 60 == 90 == 18 * 5 and 30 + 72 == 102 and 18 * 6 == 108))
# Example D
checks.append(("ExD(i) all reals", sol(3 * (n + 2) <= 3 * n + 10, n) == S.Reals))
checks.append(("ExD(ii) no solution", sol(5 * k - 1 > 5 * k + 4, k) == EmptySet))
checks.append(("ExD checks", 3 * (-10 + 2) == -24 and 3 * (-10) + 10 == -20 and 5 * 100 - 1 == 499 and 5 * 100 + 4 == 504))
# watch out: -3y+7 > -8 -> y < 5
checks.append(("watch -3y+7>-8 -> y<5", sol(-3 * y + 7 > -8, y) == Interval.open(-oo, 5)))
# Practice
checks.append(("(a) x>5", sol(4 * x < 6 * x - 10, x) == Interval.open(5, oo)))
checks.append(("(a) checks", 4 * 5 == 20 == 6 * 5 - 10 and 4 * 6 == 24 and 6 * 6 - 10 == 26))
checks.append(("(b) p<=3", sol(8 - 3 * p >= 2 * p - 7, p) == Interval(-oo, 3)))
checks.append(("(b) checks", 8 - 9 == -1 == 2 * 3 - 7))
checks.append(("(c) w<3", sol(2 * (w + 5) > 6 * w - 2, w) == Interval.open(-oo, 3)))
checks.append(("(c) checks", 2 * (3 + 5) == 16 == 6 * 3 - 2))
checks.append(("(d) t<=5", sol(Q(14, 10) * t + Q(6, 10) <= Q(9, 10) * t + Q(31, 10), t) == Interval(-oo, 5)))
checks.append(("(d) checks", abs(1.4 * 5 + 0.6 - 7.6) < 1e-9 and abs(0.9 * 5 + 3.1 - 7.6) < 1e-9))
checks.append(("(e) all reals", sol(4 * (h - 2) < 4 * h + 1, h) == S.Reals))
checks.append(("(f) no solutions", sol(6 + 7 * q >= 7 * (q + 2), q) == EmptySet))
checks.append(("(g) d>4", sol(Q(35, 10) + Q(225, 100) * d < Q(15, 10) + Q(275, 100) * d, d) == Interval.open(4, oo)))
checks.append(("(g) checks", abs(3.5 + 2.25 * 4 - 12.5) < 1e-9 and abs(1.5 + 2.75 * 4 - 12.5) < 1e-9
               and abs(3.5 + 2.25 * 6 - 17) < 1e-9 and abs(1.5 + 2.75 * 6 - 18) < 1e-9))
# "all real numbers" / "no solutions" wording and the look-at-the-other-terms rule checked against Holt-A1 §2-5 p. 128

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
