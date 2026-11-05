# GE.1.4 check: distances, perimeters and missing coordinates recomputed.
from sympy import sqrt, symbols, Eq, solve, N
y, x = symbols('y x')
dist = lambda p, q: sqrt((q[0] - p[0])**2 + (q[1] - p[1])**2)

print(dist((1, 2), (7, 10)) == 10)                                   # Ex A
print(dist((-3, 5), (2, -1)) == sqrt(61) and abs(N(sqrt(61)) - 7.81) < 0.005)   # Ex B
J, K, L = (-2, -1), (4, -1), (1, 3)
print(dist(J, K) == 6 and dist(K, L) == 5 and dist(L, J) == 5 and dist(J, K) + dist(K, L) + dist(L, J) == 16)  # Ex C
print(sorted(solve(Eq((7 - 1)**2 + (y + 2)**2, 100), y)) == [-10, 6])  # Ex D
print(sqrt(72) == 6*sqrt(2) and sqrt(45) == 3*sqrt(5))                # mistakes
# Practice
print(dist((0, 0), (5, 12)) == 13)                                   # (a)
print(dist((-4, 3), (4, -3)) == 10)                                  # (b)
print(dist((2, -5), (-4, 1)) == 6*sqrt(2) and abs(N(6*sqrt(2)) - 8.49) < 0.005)   # (c)
print(dist((-1, -1), (2, 5)) == 3*sqrt(5) and abs(N(3*sqrt(5)) - 6.71) < 0.005)   # (d)
A, B, C, D = (0, 0), (4, 3), (4, 8), (0, 5)
sides = [dist(A, B), dist(B, C), dist(C, D), dist(D, A)]
print(sides == [5, 5, 5, 5] and sum(sides) == 20)                    # (e)
d1, d2 = dist((1, 3), (6, 1)), dist((1, 3), (-2, 7))
print(d1 == sqrt(29) and d2 == 5 and d2 < d1 and abs(N(d1) - 5.39) < 0.005)   # (f)
print(sorted(solve(Eq((x - 2)**2 + (-2 - 4)**2, 100), x)) == [-6, 10])        # (g)
dd = dist((-3, 2), (5, 8))
from fractions import Fraction as Fr
print(dd == 10 and dd * Fr(1, 10) == 1 and (8 + 6) * Fr(1, 10) == Fr(14, 10))        # (h)
