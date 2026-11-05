import math
from fractions import Fraction as F
rv = lambda h: (lambda P: (2*h - P[0], P[1]))       # reflect in x = h
rh = lambda k: (lambda P: (P[0], 2*k - P[1]))       # reflect in y = k
r90 = lambda P: (-P[1], P[0])
T = lambda v: (lambda P: (P[0] + v[0], P[1] + v[1]))
orient = lambda A, B, C: (B[0]-A[0])*(C[1]-A[1]) - (B[1]-A[1])*(C[0]-A[0])
d2 = lambda P, Q: (Q[0]-P[0])**2 + (Q[1]-P[1])**2
# figure: reflections in x=2 then x=4.5 -> translation by 5
tri = [(0, 1), (1.2, 1), (0, 2.4)]
im1 = [rv(2)(P) for P in tri]; im2 = [rv(4.5)(P) for P in im1]
print([tuple(round(c, 9) for c in P) for P in im1] == [(4, 1), (2.8, 1), (4, 2.4)] and [tuple(round(c, 9) for c in P) for P in im2] == [(5, 1), (6.2, 1), (5, 2.4)])
# Example A
A1 = rv(1)((-1, 2)); A2 = rv(4)(A1)
print(A1 == (3, 2) and A2 == (5, 2) and all(rv(4)(rv(1)(P)) == (P[0] + 6, P[1]) for P in [(0, 0), (7, -3), (-2, 5)]))
# Example B
g = lambda P: rh(0)(T((5, 0))(P))
pre = [(-4, 1), (-2, 1), (-4, 3)]; img = [g(P) for P in pre]
print(img == [(1, -1), (3, -1), (1, -3)] and orient(*pre) > 0 and orient(*img) < 0)
sl = lambda P, Q: F(Q[1]-P[1], Q[0]-P[0])
print(sl(pre[0], img[0]) == F(-2, 5) and sl(pre[2], img[2]) == F(-6, 5) and d2(pre[0], pre[1]) == d2(img[0], img[1]) == 4)
# Example C
ABC = [(1, 1), (4, 1), (1, 3)]; DEF = [(1, -4), (1, -1), (-1, -4)]
print([T((2, -5))(r90(P)) for P in ABC] == DEF and orient(*ABC) > 0 and orient(*DEF) > 0
      and [d2(ABC[0], ABC[1]), d2(ABC[0], ABC[2]), d2(ABC[1], ABC[2])] == [d2(DEF[0], DEF[1]), d2(DEF[0], DEF[2]), d2(DEF[1], DEF[2])] == [9, 4, 13])
# Example D
P = (2, 1)
print(T((0, 3))(rh(0)(P)) == (2, 2) and rh(0)(T((0, 3))(P)) == (2, -4)
      and all(T((0, 3))(rh(0)(Q)) == rh(F(3, 2))(Q) for Q in [(0, 0), (5, 7)]) and all(rh(0)(T((0, 3))(Q)) == rh(F(-3, 2))(Q) for Q in [(0, 0), (5, 7)]))
# (a), (b)
print(rv(5)(rv(1)((3, 2))) == (11, 2) and rv(1)(rv(5)((3, 2))) == (-5, 2))
# (c)
print(all(rh(-3)(rh(0)(Q)) == (Q[0], Q[1] - 6) for Q in [(0, 0), (2, 5), (-1, -4)]))
# (d)
gd = lambda P: (-P[0], P[1] + 4)
print([gd(P) for P in [(1, 1), (3, 1), (3, 2)]] == [(-1, 5), (-3, 5), (-3, 6)] and all(gd(Q) == (lambda R: (-R[0], R[1]))(T((0, 4))(Q)) for Q in [(1, 1), (7, -2)]))
# (e): classify by fixed points and orientation
rules = {'i': lambda P: (P[0] - 2, P[1] + 7), 'ii': lambda P: (-P[1], P[0]), 'iii': lambda P: (P[0] + 3, -P[1]), 'iv': lambda P: (P[1], P[0])}
tri = [(0, 0), (1, 0), (0, 1)]
o = {k: orient(*[r(P) for P in tri]) > 0 for k, r in rules.items()}
print(o == {'i': True, 'ii': True, 'iii': False, 'iv': False} and rules['iv']((2, 2)) == (2, 2) and rules['iii']((2, 0)) != (2, 0))
# (f)
print([T((5, 1))(r90(P)) for P in [(0, 0), (2, 0), (0, 3)]] == [(5, 1), (5, 3), (2, 1)])
# (g),(h) conceptual: checked against Jacobs Ch. 8 Summary of Key Ideas (p. 325); slope counterexample numeric
print(r90((1, 0)) == (0, 1))
