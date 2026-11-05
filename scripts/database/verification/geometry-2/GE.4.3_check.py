import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, solve_univariate_inequality, Interval, Rational, S, And, reduce_inequalities

x = symbols("x", real=True)
items = []


def is_tri(a, b, c):
    s = sorted([a, b, c])
    return s[0] + s[1] > s[2]


def solve_all(ineqs):
    out = S.Reals
    for q in ineqs:
        out = out.intersect(solve_univariate_inequality(q, x, relational=False))
    return out


# Proof figure: A(0,0) B(5,0) C(6.0261,2.8191) D(8,0)
A, B, C, D = (0, 0), (5, 0), (6.0261, 2.8191), (8, 0)
items.append(("proof BC = BD = 3", abs(dist(B, C) - 3) < 1e-3 and close(dist(B, D), 3)))
items.append(("proof angle1 = angle2", abs(angle(B, D, C) - angle(B, C, D)) < 1e-2))
items.append(("proof ACD > angle1 and AD > AC", angle(A, C, D) > angle(B, D, C) and dist(A, D) > dist(A, C)))
items.append(("proof AB + BC > AC", dist(A, B) + dist(B, C) > dist(A, C)))
# arcs figure: circles r=2 at 0 and r=3 at 6 do not meet
items.append(("arcs 2+3 < 6", 2 + 3 < 6))

# Example A
items.append(("ExA (1) yes", is_tri(4, 7, 10)))
items.append(("ExA (2) no", not is_tri(3, 5, 9)))
items.append(("ExA (3) no (equal)", not is_tri(5, 6, 11) and 5 + 6 == 11))
# Example B
rng = solve_all([8 + 13 > x, 8 + x > 13, 13 + x > 8])
items.append(("ExB 5 < x < 21", rng == Interval.open(5, 21)))
items.append(("ExB x=12 works", is_tri(8, 13, 12)))
# figure: A1 at 25 deg, A2 at 150 deg, length 8 from B; third sides between 5 and 21
A1 = (8 * math.cos(math.radians(25)), 8 * math.sin(math.radians(25)))
A2 = (8 * math.cos(math.radians(150)), 8 * math.sin(math.radians(150)))
items.append(("ExB fig third sides in range", 5 < dist(A1, (13, 0)) < 21 and 5 < dist(A2, (13, 0)) < 21))
# Example C
rngC = solve_all([(x + 2) + (x + 5) > 3 * x - 4, (x + 2) + (3 * x - 4) > x + 5, (x + 5) + (3 * x - 4) > x + 2, 3 * x - 4 > 0])
items.append(("ExC 7/3 < x < 11", rngC == Interval.open(Rational(7, 3), 11)))
items.append(("ExC x=5 sides 7,10,11 ok", is_tri(7, 10, 11)))
items.append(("ExC x=11 fails", not is_tri(13, 16, 29)))

# (a)
items.append(("(a) results", [is_tri(6, 9, 14), is_tri(2.5, 4, 6.5), is_tri(7, 7, 13)] == [True, False, True]))
# (b)
items.append(("(b) 7 < x < 17", solve_all([5 + 12 > x, 5 + x > 12, 12 + x > 5]) == Interval.open(7, 17)))
items.append(("(b) isosceles 5,11 -> 11", not is_tri(5, 5, 11) and is_tri(5, 11, 11)))
# (c)
items.append(("(c) 5 lengths", [n for n in range(1, 20) if is_tri(7, 3, n)] == [5, 6, 7, 8, 9]))
# (d)
items.append(("(d) 11/3 < x < 19", solve_all([2 * x + x + 4 > 15, 2 * x + 15 > x + 4, x + 4 + 15 > 2 * x, x > 0]) == Interval.open(Rational(11, 3), 19)))
# (e) quadrilateral figure check numerically
A, B, C, D = (0, 0), (1.5, 3), (5, 3.5), (7, 0)
items.append(("(e) AB+BC+CD > AD", dist(A, B) + dist(B, C) + dist(C, D) > dist(A, D)))
# (f)
items.append(("(f) 7+4 = 11 collinear", 7 + 4 == 11))
# (g)
items.append(("(g) 7 < d < 43", solve_all([18 + 25 > x, 18 + x > 25, 25 + x > 18]) == Interval.open(7, 43)))
# (h)
per = [p for p in (18, 21, 29, 31) if 18 < p < 30]
items.append(("(h) 21 and 29", per == [21, 29]))
# Theorem 15 wording and Euclid's proof checked against Jacobs-Geo Ch. 5 L. 4 p. 201.
report(items)
