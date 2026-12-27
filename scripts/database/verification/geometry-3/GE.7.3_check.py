import math
from fractions import Fraction as F
r90 = lambda P: (-P[1], P[0]); r180 = lambda P: (-P[0], -P[1]); r270 = lambda P: (P[1], -P[0])
def rot(P, deg):
    t = math.radians(deg); c, s = round(math.cos(t), 12), round(math.sin(t), 12)
    return (P[0]*c - P[1]*s, P[0]*s + P[1]*c)
close = lambda P, Q: all(abs(a - b) < 1e-9 for a, b in zip(P, Q))
# table rules agree with Kiselev's formula
print(close(r90((4, 1)), rot((4, 1), 90)) and close(r180((4, 1)), rot((4, 1), 180)) and close(r270((4, 1)), rot((4, 1), 270))
      and r90((4, 1)) == (-1, 4) and r180((4, 1)) == (-4, -1) and r270((4, 1)) == (1, -4))
# figure 1: 70 degree rotation
print(all(close(rot(P, 70), Q) or max(abs(a - b) for a, b in zip(rot(P, 70), Q)) < 1e-3 for P, Q in
          [((2.5, 0.4), (0.479, 2.486)), ((4.5, 1), (0.599, 4.571)), ((3, 2.2), (-1.041, 3.572))]))
# figure 2: reflections in lines at 0 and 50 degrees give a 100 degree rotation
def refl(P, deg):
    t = math.radians(2*deg); return (P[0]*math.cos(t) + P[1]*math.sin(t), P[0]*math.sin(t) - P[1]*math.cos(t))
A = (3*math.cos(math.radians(-30)), 3*math.sin(math.radians(-30)))
A1 = refl(A, 0); A2 = refl(A1, 50)
print(max(abs(a - b) for a, b in zip(A1, (2.598, 1.5))) < 1e-3 and max(abs(a - b) for a, b in zip(A2, (1.026, 2.819))) < 1e-3 and close(A2, rot(A, 100)))
# Example A
T = [(1, 1), (4, 2), (2, 4)]
print([r90(P) for P in T] == [(-1, 1), (-2, 4), (-4, 2)] and F(2, 4) * F(4, -2) == -1)
# Example B
P = (3, -5)
print(r180(P) == (-3, 5) and r270(P) == (-5, -3) and close(rot(P, -90), (-5, -3)))
# Example C
P1 = (4, -1); P2 = (P1[1], P1[0])
print(P2 == (-1, 4) == r90((4, 1)))
# Example D
print(r270((2, 5)) == (5, -2) and F(5, 2) * F(-2, 5) == -1)
# (a)-(d)
print(r90((6, -2)) == (2, 6) and r180((-3, 4)) == (3, -4) and r270((-1, -7)) == (-7, 1) and close(rot((5, 3), -90), (3, -5)))
# (e)
print([r90(P) for P in [(0, 2), (3, 2), (3, 5)]] == [(-2, 0), (-2, 3), (-5, 3)])
# (f)
print(r270((-4, 6)) == (6, 4) and r90((6, 4)) == (-4, 6))
# (g)
f = lambda P: (lambda Q: (Q[0], -Q[1]))((-P[0], P[1]))
print(all(f(P) == r180(P) for P in [(1, 2), (-3, 5), (0, 7)]))
# (h)
A = (2, 1); B = refl(refl(A, 10), 50)
print(close(B, rot(A, 80)))
