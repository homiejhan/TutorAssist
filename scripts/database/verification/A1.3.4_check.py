#!/usr/bin/env python3
"""A1.3.4 — recompute every example result and answer-key answer from the problem statement."""
import sympy as sp
from sympy import oo, Interval, S, Union, EmptySet

x, y, w, n, t, m, a = sp.symbols("x y w n t m a", real=True)


def sol(ineq, v):
    return sp.solveset(ineq, v, S.Reals)


def AND(i1, i2, v):
    return sol(i1, v).intersect(sol(i2, v))


def OR(i1, i2, v):
    return Union(sol(i1, v), sol(i2, v))


checks = []
# Key idea: x>2 AND x<6 = (2,6); x<2 OR x>6
checks.append(("key AND (2,6)", AND(x > 2, x < 6, x) == Interval.open(2, 6)))
checks.append(("key OR", OR(x < 2, x > 6, x) == Union(Interval.open(-oo, 2), Interval.open(6, oo))))
checks.append(("key -5<=2x+3<9 -> [-4,3)", AND(-5 <= 2 * x + 3, 2 * x + 3 < 9, x) == Interval.Ropen(-4, 3)))
checks.append(("key special AND empty", AND(x > 3, x < 1, x) == EmptySet))
checks.append(("key special OR all reals", OR(x < 5, x > 2, x) == S.Reals))
# Example A: -7 <= 3x-1 < 8 -> [-2, 3)
checks.append(("ExA [-2,3)", AND(-7 <= 3 * x - 1, 3 * x - 1 < 8, x) == Interval.Ropen(-2, 3)))
checks.append(("ExA checks", 3 * (-2) - 1 == -7 and 3 * 3 - 1 == 8 and 3 * 0 - 1 == -1))
# Example B: 2y+5<1 OR y-3>=2 -> (-oo,-2) U [5,oo)
checks.append(("ExB union", OR(2 * y + 5 < 1, y - 3 >= 2, y) == Union(Interval.open(-oo, -2), Interval(5, oo))))
checks.append(("ExB checks", 2 * (-3) + 5 == -1 and 6 - 3 == 3 and not (5 < 1) and not (-3 >= 2)))
# Example C: w>2 AND w<=10 -> (2,10]
checks.append(("ExC (2,10]", AND(w > 2, w <= 10, w) == Interval.Lopen(2, 10)))
# Example D: graph closed -1 left, open 4 right -> x<=-1 OR x>4
checks.append(("ExD union", OR(x <= -1, x > 4, x) == Union(Interval(-oo, -1), Interval.open(4, oo))))
# Watch out: -6 <= -2x < 4 -> (-2, 3]
checks.append(("watch -6<=-2x<4 -> (-2,3]", AND(-6 <= -2 * x, -2 * x < 4, x) == Interval.Lopen(-2, 3)))
# Practice
checks.append(("(a) (-3,3]", AND(1 < n + 4, n + 4 <= 7, n) == Interval.Lopen(-3, 3)))
checks.append(("(a) checks", 3 + 4 == 7 and -3 + 4 == 1 and 0 + 4 == 4))
checks.append(("(b) [-3,2)", AND(-11 <= 4 * x + 1, 4 * x + 1 < 9, x) == Interval.Ropen(-3, 2)))
checks.append(("(b) checks", 4 * (-3) + 1 == -11 and 4 * 2 + 1 == 9))
checks.append(("(c) union", OR(3 * t - 2 >= 10, t + 6 < 1, t) == Union(Interval.open(-oo, -5), Interval(4, oo))))
checks.append(("(c) checks", -6 + 6 == 0 and 3 * 4 - 2 == 10 and not (3 * 0 - 2 >= 10) and not (0 + 6 < 1)))
checks.append(("(d) union", OR(m / 2 > 3, -2 * m > 6, m) == Union(Interval.open(-oo, -3), Interval.open(6, oo))))
checks.append(("(d) checks", -2 * (-4) == 8 and 8 / 2 == 4 and not (0 / 2 > 3) and not (-2 * 0 > 6)))
checks.append(("(e)(i) [0,5)", AND(x >= 0, x < 5, x) == Interval.Ropen(0, 5)))
checks.append(("(e)(ii) union", OR(x < -2, x >= 3, x) == Union(Interval.open(-oo, -2), Interval(3, oo))))
checks.append(("(f) [50,240]", AND(a >= 50, a <= 240, a) == Interval(50, 240)))
checks.append(("(g) no solutions", AND(x + 3 > 7, x - 1 < 2, x) == EmptySet))
checks.append(("(g) parts", sol(x + 3 > 7, x) == Interval.open(4, oo) and sol(x - 1 < 2, x) == Interval.open(-oo, 3)))
# AND/OR, intersection/union, "all three parts" method and the graph-reading rules checked against Holt-A1 §2-6 pp. 134–137;
# union symbol and bounded-interval notation checked against Blakely-ACA §2.4 pdf pp. 67, 70

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
