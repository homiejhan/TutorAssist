import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, solve_univariate_inequality, Interval, And, S

x = symbols("x", real=True)
items = []

# Theorem figure: B(0,0) C(5,0) D(8,0) A(1.5,3.5): ACD > A and ACD > B
A, B, C, D = (1.5, 3.5), (0, 0), (5, 0), (8, 0)
ext = angle(A, C, D)
items.append(("thm fig ACD > A", ext > angle(B, A, C)))
items.append(("thm fig ACD > B", ext > angle(A, B, C)))
# Proof figure: M midpoint of AC, P with BM = MP; angle ACP = angle A; P inside angle ACD
M = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
P = (2 * M[0] - B[0], 2 * M[1] - B[1])
items.append(("proof M, P coordinates", close(M[0], 3.25) and close(M[1], 1.75) and close(P[0], 6.5) and close(P[1], 3.5)))
items.append(("proof angle 3 = angle A", close(angle(A, C, P), angle(B, A, C))))
items.append(("proof angle ACD = 3 + 4", close(angle(A, C, P) + angle(P, C, D), ext)))

# Example A: properties (conceptual, checked against Jacobs-Geo Ch. 5 L. 1 p. 185)
items.append(("ExA (2) 3x>18 -> x>6", solve_univariate_inequality(3 * x > 18, x, relational=False) == Interval.open(6, S.Infinity)))
# Example B: Q(0,0) R(5,0) S(8,0) P from Q 5.9155 at 65
Q, R, Ss = (0, 0), (5, 0), (8, 0)
Pp = (5.9155 * math.cos(math.radians(65)), 5.9155 * math.sin(math.radians(65)))
items.append(("ExB angle PRS = 115", abs(angle(Pp, R, Ss) - 115) < 0.01))
items.append(("ExB angle Q = 65, P = 50", abs(angle(Pp, Q, R) - 65) < 0.01 and abs(angle(Q, Pp, R) - 50) < 0.01))
items.append(("ExB both < 115; 120 impossible", 65 < 115 and 50 < 115 and not (120 < 115)))
items.append(("ExB angle PRQ = 180 - 115 = 65 (linear pair)", abs(angle(Pp, R, Q) - (180 - 115)) < 0.01))
# Example C: 5x-30 < 3x+10 and 5x-30 > 0
sol = solve_univariate_inequality(And(5 * x - 30 < 3 * x + 10, 5 * x - 30 > 0), x, relational=False) if False else None
s1 = solve_univariate_inequality(5 * x - 30 < 3 * x + 10, x, relational=False)
s2 = solve_univariate_inequality(5 * x - 30 > 0, x, relational=False)
items.append(("ExC 6 < x < 20", s1.intersect(s2) == Interval.open(6, 20)))
items.append(("ExC x=10 gives 20<40", 5 * 10 - 30 == 20 and 3 * 10 + 10 == 40))
# Example D
A, C, B, D, E = (0, 0), (7, 0), (2, 4), (4.5, 0), (3, 2.4)
items.append(("ExD E on BD", close((E[0] - B[0]) * (D[1] - B[1]) - (E[1] - B[1]) * (D[0] - B[0]), 0)))
aeb, adb, c = angle(A, E, B), angle(A, D, B), angle(A, C, B)
items.append(("ExD AEB > ADB > C", aeb > adb > c))
items.append(("ExD values 96.7, 58.0, 38.7", abs(aeb - 96.7) < 0.05 and abs(adb - 58.0) < 0.05 and abs(c - 38.7) < 0.05))

# (c) only 40 < 128
items.append(("(c) only 40", [v for v in (40, 128, 135) if v < 128] == [40]))
# (d) 2x+25 < 4x-5 and 4x-5 < 180
d1 = solve_univariate_inequality(2 * x + 25 < 4 * x - 5, x, relational=False)
d2 = solve_univariate_inequality(4 * x - 5 < 180, x, relational=False)
items.append(("(d) 15 < x < 46.25", d1.intersect(d2) == Interval.open(15, S(185) / 4)))
# (e) generic check: A(1.5,3.5), B(0,0), C(5,0), D(2.5,0)
A, B, C, D = (1.5, 3.5), (0, 0), (5, 0), (2.5, 0)
items.append(("(e) ADC > B", angle(A, D, C) > angle(A, B, C)))
# (f) B(0,0) C(5,0) D(7.5,0) A(1.5,3.5) E(3.25,1.75)
B, C, D, A, E = (0, 0), (5, 0), (7.5, 0), (1.5, 3.5), (3.25, 1.75)
items.append(("(f) ACD > EBC", angle(A, C, D) > angle(E, B, C)))
items.append(("(f) ACD > ABE", angle(A, C, D) > angle(A, B, E)))
items.append(("(f) ABC = ABE + EBC", close(angle(A, B, C), angle(A, B, E) + angle(E, B, C))))
# (g) exterior at C = 90, not > 90
items.append(("(g) 180-90 = 90 not > 90", not (180 - 90 > 90)))
# (h) T(10, 2.6795): angle TBF = 15, TCF ~ 28.2
B, C, F, T = (0, 0), (5, 0), (10, 0), (10, 2.6795)
items.append(("(h) TBF = 15", abs(angle(T, B, F) - 15) < 0.01))
items.append(("(h) TCF ~ 28.2 > 15", abs(angle(T, C, F) - 28.2) < 0.05))
# Theorem 12 wording checked against Jacobs-Geo Ch. 5 L. 2 p. 191 and Summary p. 206.
report(items)
