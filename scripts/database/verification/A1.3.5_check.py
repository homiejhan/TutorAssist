#!/usr/bin/env python3
"""A1.3.5 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import oo, Interval, S, Union, EmptySet, FiniteSet, Abs

x, m, n, y, t, k, T = sp.symbols("x m n y t k T", real=True)


def sol(ineq, v):
    return sp.solveset(ineq, v, S.Reals)


checks = []
# Key idea
checks.append(("key |x|<5 = (-5,5)", sol(Abs(x) < 5, x) == Interval.open(-5, 5)))
checks.append(("key |x|>5", sol(Abs(x) > 5, x) == Union(Interval.open(-oo, -5), Interval.open(5, oo))))
checks.append(("key |-7|=7", abs(-7) == 7))
# Example A: |2x-1| <= 7 -> [-3,4]
checks.append(("ExA [-3,4]", sol(Abs(2 * x - 1) <= 7, x) == Interval(-3, 4)))
checks.append(("ExA checks", abs(2 * 4 - 1) == 7 and abs(2 * (-3) - 1) == 7 and abs(-1) == 1 and abs(2 * 5 - 1) == 9))
# Example B: 3|x+2| - 4 > 11 -> x<-7 or x>3
checks.append(("ExB union", sol(3 * Abs(x + 2) - 4 > 11, x) == Union(Interval.open(-oo, -7), Interval.open(3, oo))))
checks.append(("ExB checks", 3 * abs(-8 + 2) - 4 == 14 and 3 * abs(4 + 2) - 4 == 14 and 3 * abs(2) - 4 == 2))
# Example C: |m - 2000| <= 15 -> [1985, 2015]
checks.append(("ExC [1985,2015]", sol(Abs(m - 2000) <= 15, m) == Interval(1985, 2015)))
checks.append(("ExC checks", abs(2015 - 2000) == 15 and abs(1985 - 2000) == 15 and abs(2020 - 2000) == 20))
# Example D
checks.append(("ExD(i) all reals", sol(Abs(x - 6) + 9 > 4, x) == S.Reals))
checks.append(("ExD(ii) none", sol(2 * Abs(x + 1) <= -8, x) == EmptySet))
checks.append(("ExD checks", abs(6 - 6) + 9 == 9 and abs(100 - 6) + 9 == 103))
# Practice
checks.append(("(a) (-6,6)", sol(Abs(x) - 2 < 4, x) == Interval.open(-6, 6)))
checks.append(("(a) checks", abs(0) - 2 == -2 and abs(6) - 2 == 4))
checks.append(("(b) [-8,2]", sol(Abs(n + 3) <= 5, n) == Interval(-8, 2)))
checks.append(("(b) checks", abs(2 + 3) == 5 and abs(-8 + 3) == 5 and abs(0 + 3) == 3))
checks.append(("(c) union", sol(Abs(2 * y - 5) > 3, y) == Union(Interval.open(-oo, 1), Interval.open(4, oo))))
checks.append(("(c) checks", abs(2 * 0 - 5) == 5 and abs(2 * 5 - 5) == 5 and abs(2 * 2 - 5) == 1))
checks.append(("(d) union", sol(4 * Abs(t - 1) + 2 >= 14, t) == Union(Interval(-oo, -2), Interval(4, oo))))
checks.append(("(d) checks", 4 * abs(-2 - 1) + 2 == 14 and 4 * abs(1 - 1) + 2 == 2))
checks.append(("(e) none", sol(Abs(k - 7) + 10 < 3, k) == EmptySet))
checks.append(("(f) all reals", sol(5 * Abs(x + 4) >= -10, x) == S.Reals))
checks.append(("(g) [65,71]", sol(Abs(T - 68) <= 3, T) == Interval(65, 71)))
checks.append(("(g) checks", abs(71 - 68) == 3 and abs(72 - 68) == 4))
checks.append(("(h) x=3 only", sol(Abs(x - 3) <= 0, x) == FiniteSet(3)))
checks.append(("(h) check 3.1", abs(3.1 - 3) > 0))
# the < / > rules, "isolate first", and the special cases checked against Holt-A1 §2-7 pp. 142–144

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
