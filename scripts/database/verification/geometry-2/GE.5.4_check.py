import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve, Rational

x = symbols("x")
items = []
r = math.radians
# Proof figure: A(0,0) C(7,0) B(2.5,3.5), D, E on y=3.5
A, C, B, D, E = (0, 0), (7, 0), (2.5, 3.5), (-1.5, 3.5), (6.5, 3.5)
items.append(("proof angle1 = A", close(angle(D, B, A), angle(B, A, C))))
items.append(("proof angle3 = C", close(angle(C, B, E), angle(B, C, A))))
items.append(("proof 1+2+3 = 180", close(angle(D, B, A) + angle(A, B, C) + angle(C, B, E), 180)))
# Thm 21 figure
A, B, C, D = (1.5, 3.5), (0, 0), (5, 0), (8, 0)
items.append(("T21 ACD = A + B", close(angle(A, C, D), angle(B, A, C) + angle(A, B, C))))
# Example A
xs = solve(Eq(2 * x + 3 * x + 10 + 4 * x - 10, 180), x)
items.append(("ExA x=20 -> 40,70,70", xs == [20] and (2 * 20, 3 * 20 + 10, 4 * 20 - 10) == (40, 70, 70)))
# Example B
xs = solve(Eq(5 * x - 12, 2 * x + 10 + x + 22), x)
items.append(("ExB x=22", xs == [22]))
items.append(("ExB 54, 44, 98, 82", (2 * 22 + 10, 22 + 22, 5 * 22 - 12, 180 - (5 * 22 - 12)) == (54, 44, 98, 82)))
B, C, D = (0, 0), (5, 0), (8, 0)
A = (6.1202 * math.cos(r(44)), 6.1202 * math.sin(r(44)))
items.append(("ExB figure angles 44, 54, 98", abs(angle(A, B, C) - 44) < 0.01 and abs(angle(B, A, C) - 54) < 0.01 and abs(angle(A, C, D) - 98) < 0.01))
# Example C
items.append(("ExC (1) 67", (180 - 46) / 2 == 67))
xs = solve(Eq(x + 3 * x, 90), x)
items.append(("ExC (2) 22.5, 67.5", xs == [Rational(45, 2)] and 3 * Rational(45, 2) == Rational(135, 2)))
# Example D
A, C, B, D = (0, 0), (8, 0), (4.6004, 5.8883), (4.1887, 0)
items.append(("ExD angle A = 52, ABC = 68", abs(angle(B, A, C) - 52) < 0.01 and abs(angle(A, B, C) - 68) < 0.01))
items.append(("ExD BD bisects", abs(angle(A, B, D) - 34) < 0.01 and abs(angle(D, B, C) - 34) < 0.01))
items.append(("ExD BDC = 86", abs(angle(B, D, C) - 86) < 0.01))
# (a)
items.append(("(a) 65", 180 - 47 - 68 == 65))
# (b)
xs = solve(Eq(x + 2 * x + 15 + 3 * x - 15, 180), x)
items.append(("(b) 30, 75, 75", xs == [30] and (30, 2 * 30 + 15, 3 * 30 - 15) == (30, 75, 75)))
# (c)
items.append(("(c) B = 67, ACB = 56", 124 - 57 == 67 and 180 - 124 == 56 and 57 + 67 + 56 == 180))
# (d)
xs = solve(Eq(x + 2 * x + 18, 90), x)
items.append(("(d) 24, 66", xs == [24] and 2 * 24 + 18 == 66))
# (e)
items.append(("(e) 104; 95+95 > 180", 180 - 2 * 38 == 104 and 95 + 95 > 180))
# (f) numeric check on a triangle
angs = sss_angles(5, 6, 7)
items.append(("(f) exterior sum 360", close(sum(180 - t for t in angs), 360)))
# (g)
A, B, C = (3, 4), (0.5005, 0), (6.73, 0)
L1, L2 = (-1, 4), (8, 4)
items.append(("(g) given angles 58 and 47", abs(angle(L1, A, B) - 58) < 0.01 and abs(angle(C, A, L2) - 47) < 0.01))
items.append(("(g) B=58, C=47, A=75", abs(angle(A, B, C) - 58) < 0.01 and abs(angle(A, C, B) - 47) < 0.01 and abs(angle(B, A, C) - 75) < 0.01))
# (h)
items.append(("(h) 180.4", abs(61.4 + 72.9 + 46.1 - 180.4) < 1e-9))
# Theorem 20/21 and corollaries wording checked against Jacobs-Geo Ch. 6 L. 5 p. 237.
report(items)
