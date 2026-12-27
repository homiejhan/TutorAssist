import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, solve_univariate_inequality, Interval, S, Rational

x = symbols("x", real=True)
items = []
r = math.radians


def third(a, b, deg):
    return math.sqrt(a * a + b * b - 2 * a * b * math.cos(r(deg)))


def inc_angle(a, b, c):
    return math.degrees(math.acos((a * a + b * b - c * c) / (2 * a * b)))


def solve_all(ineqs):
    out = S.Reals
    for q in ineqs:
        out = out.intersect(solve_univariate_inequality(q, x, relational=False))
    return out


# Hinge figure: 5, 4 with 70 vs 40
items.append(("fig BC > EF", third(5, 4, 70) > third(5, 4, 40)))
# Proof figure
A, B, C, K, M = (0, 0), (5, 0), (1.3681, 3.7588), (3.0642, 2.5712), (2.1009, 3.0004)
items.append(("proof AK = AC = 4", abs(dist(A, K) - 4) < 1e-3 and abs(dist(A, C) - 4) < 1e-3))
items.append(("proof angle BAK = 40", abs(angle(B, A, K) - 40) < 0.01))
items.append(("proof BK = EF", abs(dist(B, K) - third(5, 4, 40)) < 1e-3))
items.append(("proof M on BC and AM bisects KAC", abs(dist(B, M) + dist(M, C) - dist(B, C)) < 1e-3 and abs(angle(K, A, M) - angle(M, A, C)) < 0.01))
items.append(("proof KM = CM", abs(dist(K, M) - dist(C, M)) < 1e-3))
items.append(("proof BK < BM + MK = BC", dist(B, K) < dist(B, M) + dist(M, K)))

# Example A
qr, tu = third(7, 5, 82), third(7, 5, 58)
items.append(("ExA QR > TU", qr > tu))
items.append(("ExA QR ~ 8.0, TU ~ 6.1", abs(qr - 8.0) < 0.05 and abs(tu - 6.1) < 0.05))
# Example B
aB, aE = inc_angle(9, 6, 11), inc_angle(9, 6, 8)
items.append(("ExB B > E", aB > aE))
items.append(("ExB ~92.1, ~60.6", abs(aB - 92.1) < 0.05 and abs(aE - 60.6) < 0.05))
# Example C
items.append(("ExC 1.8 < x < 12", solve_all([3 * x + 15 > 5 * x - 9, 5 * x - 9 > 0, 3 * x + 15 < 180]) == Interval.open(Rational(9, 5), 12)))
items.append(("ExC x=10 -> 45 > 41", 3 * 10 + 15 == 45 and 5 * 10 - 9 == 41))
# Example D: B(0,0) C(8,0) M(4,0) A(5.4,3.4)
B, C, M, A = (0, 0), (8, 0), (4, 0), (5.4, 3.4)
items.append(("ExD AMB > AMC", angle(A, M, B) > angle(A, M, C)))
items.append(("ExD values 112, 68", abs(angle(A, M, B) - 112.4) < 0.1 and abs(angle(A, M, C) - 67.6) < 0.1))
items.append(("ExD AB ~ 6.4 > AC ~ 4.3", abs(dist(A, B) - 6.38) < 0.01 and abs(dist(A, C) - 4.28) < 0.01))

# (a) 65 < 72 -> AC < DF (any equal side lengths, e.g. 5 and 6)
items.append(("(a) AC < DF", third(5, 6, 65) < third(5, 6, 72)))
# (b) 10, 8 with 12 vs 10
items.append(("(b) J > M", inc_angle(10, 8, 12) > inc_angle(10, 8, 10)))
# (c) A(0,0) C(7,0) B at 40, D at -52, AB=AD=5
A, C = (0, 0), (7, 0)
B = (5 * math.cos(r(40)), 5 * math.sin(r(40))); D = (5 * math.cos(r(-52)), 5 * math.sin(r(-52)))
items.append(("(c) BC < DC", dist(B, C) < dist(D, C)))
# (d)
items.append(("(d) 6 < x < 7.5", solve_all([2 * x + 3 > 15, 2 * x + 3 < 18]) == Interval.open(6, Rational(15, 2))))
items.append(("(d) consistent: side opposite 57 deg with 8,10 is less than opposite 98", third(8, 10, 57) < third(8, 10, 98)))
# (e)
items.append(("(e) 15 < x < 47.5", solve_all([4 * x - 10 > 2 * x + 20, 4 * x - 10 < 180, 2 * x + 20 > 0]) == Interval.open(15, Rational(95, 2))))
# (f) generic: A(0,0) C(8,0) D(4,0) B(5.5,3): AB > BC -> ADB > CDB
A, C, D, B = (0, 0), (8, 0), (4, 0), (5.5, 3)
items.append(("(f) AB > BC and ADB > CDB", dist(A, B) > dist(B, C) and angle(A, D, B) > angle(C, D, B)))
# (g) hikers
g1, g2 = third(5, 3, 140), third(5, 3, 115)
items.append(("(g) group 1 farther, ~7.5 vs ~6.8", g1 > g2 and abs(g1 - 7.5) < 0.05 and abs(g2 - 6.8) < 0.05))
# coordinates check for group 1: east 5, turn left 40 -> heading 40 deg
P1 = (5 + 3 * math.cos(r(40)), 3 * math.sin(r(40)))
P2 = (-5 + 3 * math.cos(r(180 - 65)), 3 * math.sin(r(180 - 65)))  # west, turn right 65 -> heading 115 deg
items.append(("(g) coordinate check", abs(math.hypot(*P1) - g1) < 1e-9 and abs(math.hypot(*P2) - g2) < 1e-9))
# (h) conceptual: the Hinge Theorem needs two pairs of equal sides (statement above; standard,
# Euclid I.24/I.25; Kiselev-II p. 24 uses the converse in the same form).
report(items)
