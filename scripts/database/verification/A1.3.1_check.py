#!/usr/bin/env python3
"""A1.3.1 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import oo, Interval, S

x, t, L, m, h = sp.symbols("x t L m h", real=True)


def sol(ineq, v):
    if isinstance(ineq, sp.And):
        r = S.Reals
        for a in ineq.args:
            r = r.intersect(sp.solveset(a, v, S.Reals))
        return r
    return sp.solveset(ineq, v, S.Reals)


checks = []
# Key idea table rows
checks.append(("key x<6 is (-oo,6)", sol(x < 6, x) == Interval.open(-oo, 6)))
checks.append(("key x>=-1 is [-1,oo)", sol(x >= -1, x) == Interval(-1, oo)))
checks.append(("key x+3<9 <-> x<6", sol(x + 3 < 9, x) == Interval.open(-oo, 6)))
checks.append(("key 4<y same as y>4", sol(4 < x, x) == sol(x > 4, x)))
checks.append(("key -3<=x<4 is [-3,4)", sol(sp.And(-3 <= x, x < 4), x) == Interval.Ropen(-3, 4)))

# Example A: t >= -1.5 -> [-1.5, oo); checks t=0 true, t=-2 false
checks.append(("ExA interval", sol(t >= -1.5, t) == Interval(-1.5, oo)))
checks.append(("ExA t=0 true", bool((t >= -1.5).subs(t, 0))))
checks.append(("ExA t=-2 false", not bool((t >= -1.5).subs(t, -2))))
# Example B: graph = open at 3, shaded left -> x<3 -> (-oo,3); 2.9 in, 3.1 out
checks.append(("ExB interval", sol(x < 3, x) == Interval.open(-oo, 3)))
checks.append(("ExB 2.9 in, 3.1 out", (2.9 < 3) and not (3.1 < 3)))
# Example C: L <= 2500 and L >= 0 -> [0, 2500]; 2000 ok, 2600 not
checks.append(("ExC interval", sol(sp.And(L >= 0, L <= 2500), L) == Interval(0, 2500)))
checks.append(("ExC 2000 ok 2600 not", (2000 <= 2500) and not (2600 <= 2500)))

# Practice
checks.append(("(a) x<4 -> (-oo,4)", sol(x < 4, x) == Interval.open(-oo, 4)))
checks.append(("(b) -2.5<=m -> [-2.5,oo)", sol(-2.5 <= m, m) == Interval(-2.5, oo)))
checks.append(("(c)(i) closed at -1 right -> [-1,oo)", sol(x >= -1, x) == Interval(-1, oo)))
checks.append(("(c)(ii) open at 2.5 left -> (-oo,2.5)", sol(x < 2.5, x) == Interval.open(-oo, 2.5)))
# (d) which of -3, 0, 6.5, 7, 7.01 satisfy 12 - x >= 5
vals = [-3, 0, 6.5, 7, 7.01]
got = [v for v in vals if 12 - v >= 5]
checks.append(("(d) solutions are -3,0,6.5,7", got == [-3, 0, 6.5, 7]))
checks.append(("(d) 12-7.01=4.99", abs((12 - 7.01) - 4.99) < 1e-9))
# (e) h >= 48 -> [48, oo)
checks.append(("(e) h>=48 -> [48,oo)", sol(h >= 48, h) == Interval(48, oo)))
# (f) which of -3, -2.99, -3.01, 100 not in [-3, oo)
I = Interval(-3, oo)
notin = [v for v in [-3, -2.99, -3.01, 100] if not I.contains(v)]
checks.append(("(f) only -3.01 is out", notin == [-3.01]))
# phrase table checked against Holt-A1 §2-1 p. 102 ("No more than" = <=, "At least" = >=)
# circle convention checked against Holt-A1 §2-1 p. 101 (solid = endpoint is a solution)
# interval order / bracket rules checked against Blakely-ACA §2.4 pdf p. 67

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
