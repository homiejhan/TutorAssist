import math
from fractions import Fraction as F
rx = lambda P: (P[0], -P[1]); ry = lambda P: (-P[0], P[1]); rd = lambda P: (P[1], P[0]); ra = lambda P: (-P[1], -P[0])
mid = lambda P, Q: (F(P[0] + Q[0], 2), F(P[1] + Q[1], 2))
def reflect(P, a, b, c):  # reflect in line ax + by = c
    d = (a*P[0] + b*P[1] - c) / F(a*a + b*b)
    return (P[0] - 2*a*d, P[1] - 2*b*d)
orient = lambda A, B, C: (B[0]-A[0])*(C[1]-A[1]) - (B[1]-A[1])*(C[0]-A[0])
# table rules vs general reflection formula
P = (5, 2)
print(rx(P) == reflect(P, 0, 1, 0) == (5, -2) and ry(P) == reflect(P, 1, 0, 0) == (-5, 2)
      and rd(P) == reflect(P, 1, -1, 0) == (2, 5) and ra(P) == reflect(P, 1, 1, 0) == (-2, -5))
# definition figure: P' is reflection of P in line through (-1,-0.5),(5,2.5): x - 2y = 0
Pp = reflect((F(12, 10), 3), 1, -2, 0); print(abs(float(Pp[0]) - 3.12) < 1e-9 and abs(float(Pp[1]) + 0.84) < 1e-9)
# Example A
T = [(1, 2), (4, 3), (2, 5)]
print([rx(Q) for Q in T] == [(1, -2), (4, -3), (2, -5)] and [ry(Q) for Q in T] == [(-1, 2), (-4, 3), (-2, 5)])
print(orient(*T) > 0 and orient(*[rx(Q) for Q in T]) < 0 and mid((1, 2), (1, -2)) == (1, 0))
# Example B
T = [(2, 0), (5, 1), (3, 4)]
print([rd(Q) for Q in T] == [(0, 2), (1, 5), (4, 3)] and ra((5, 1)) == (-1, -5) and mid((5, 1), (1, 5)) == (3, 3) and mid((5, 1), (-1, -5)) == (2, -2))
# Example C
print(reflect((-1, 3), 1, 0, 2) == (5, 3) and reflect((4, 2), 0, 1, -1) == (4, -4))
# Example D: mirror y = 2x - 3  <=> 2x - y = 3
print(reflect((1, 4), 2, -1, 3) == (5, 2))
# (a)
print(rx((-3, 7)) == (-3, -7) and ry((-3, 7)) == (3, 7))
# (b)
print(rd((4, -1)) == (-1, 4) and ra((4, -1)) == (1, -4))
# (c)
print([ry(Q) for Q in [(-4, 1), (-1, 2), (-2, 5)]] == [(4, 1), (1, 2), (2, 5)])
# (d)
print(reflect((6, 1), 1, 0, 3) == (0, 1) and reflect((6, 1), 0, 1, 4) == (6, 7))
# (e)
print([ra(Q) == Q for Q in [(2, -2), (3, 3), (0, 0), (-4, 1)]] == [True, False, True, False])
# (f): mirror y = -x + 5 <=> x + y = 5
print(reflect((-1, 2), 1, 1, 5) == (3, 6))
# (g)
print(reflect((0, 0), 1, 1, 5) == (5, 5))
# (h)
tgt = rx((8, 1)); m = F(tgt[1] - 3, tgt[0] - 2); xhit = 2 + F(-3) / m
print(tgt == (8, -1) and xhit == F(13, 2) and F(0 - 3, xhit - 2) == -F(1, 1) * F(1 - 0, 8 - xhit))
