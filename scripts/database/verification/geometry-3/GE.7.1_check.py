import math
from fractions import Fraction as F
T = lambda v: (lambda P: (P[0] + v[0], P[1] + v[1]))
d2 = lambda P, Q: (Q[0] - P[0])**2 + (Q[1] - P[1])**2
# overview pictures: translation by <3,2>; reflection in y-axis; rotation 90 ccw; dilation x2
print([T((3, 2))(P) for P in [(-3, -2), (-1, -2), (-3, -1)]] == [(0, 0), (2, 0), (0, 1)])
print([(-x, y) for x, y in [(1, 1), (3, 1), (1, 2.5)]] == [(-1, 1), (-3, 1), (-1, 2.5)])
print([(-y, x) for x, y in [(1, 0.5), (3, 0.5), (1, 2)]] == [(-0.5, 1), (-0.5, 3), (-2, 1)])
print([(2*x, 2*y) for x, y in [(0.5, 0.5), (1.5, 0.5), (0.5, 1.5)]] == [(1, 1), (3, 1), (1, 3)])
# Example A
pre = [(-4, 1), (-1, 3), (-2, -1)]; img = [T((5, -2))(P) for P in pre]
print(img == [(1, -1), (4, 1), (3, -3)] and all(d2(P, Q) == 29 for P, Q in zip(pre, img)) and d2(pre[0], pre[1]) == d2(img[0], img[1]) == 13)
# Example B
v = (-1 - 3, 4 - (-2))
print(v == (-4, 6) and math.isclose(math.hypot(*v), 2*math.sqrt(13)) and round(math.hypot(*v), 1) == 7.2 and T(v)((0, 5)) == (-4, 11))
# Example C
D = (2 - 3, -1 + 5); print(D == (-1, 4) and T((3, -5))(D) == (2, -1))
# Example D
rules = [lambda x, y: (x - 3, y), lambda x, y: (x + 1, -y), lambda x, y: (2*x, y + 4)]
def is_translation(r):
    pts = [(0, 0), (1, 1), (2, -3)]
    vs = {(r(*P)[0] - P[0], r(*P)[1] - P[1]) for P in pts}
    return len(vs) == 1
print([is_translation(r) for r in rules] == [True, False, False])
# (a)
print(T((-6, 2))((4, -3)) == (-2, -1))
# (b)
print(T((-3, 7))((-1, -5)) == (-4, 2))
# (c)
print([T((2, -4))(P) for P in [(0, 0), (4, 1), (1, 3)]] == [(2, -4), (6, -3), (3, -1)])
# (d)
v = (3 - (-2), 1 - 5); print(v == (5, -4) and round(math.hypot(*v), 1) == 6.4)
# (e)
M = (-3 + 7, 0 - 2); print(M == (4, -2) and T((-7, 2))(M) == (-3, 0))
# (f)
v = (-2 - 1, 5 - 1); print(T(v)((6, -3)) == (3, 1) and math.hypot(*v) == 5)
# (g)
rules = [lambda x, y: (x + 4, y - 1), lambda x, y: (y, x), lambda x, y: (x + 2, 3*y)]
print([is_translation(r) for r in rules] == [True, False, False])
# (h)
v = (57 - 12, 28 - 40)
print(v == (45, -12) and [T(v)(P) for P in [(12, 40), (20, 40), (20, 52), (12, 52)]] == [(57, 28), (65, 28), (65, 40), (57, 40)] and round(math.hypot(*v)) == 47)
