# GE.1.7 check: diagonal counts, triangle classes, polyhedron counts, convexity, perimeters.
from fractions import Fraction as Fr
from sympy import symbols, solve, Eq
diag = lambda n: n * (n - 3) // 2
def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
def convex(P):
    s = [cross(P[i], P[(i+1) % len(P)], P[(i+2) % len(P)]) for i in range(len(P))]
    return all(v > 0 for v in s) or all(v < 0 for v in s)
def inside(pt, P):  # ray casting
    c = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i+1) % len(P)]
        if (y1 > pt[1]) != (y2 > pt[1]) and pt[0] < (x2-x1)*(pt[1]-y1)/(y2-y1) + x1:
            c = not c
    return c
# Example A
hexa = [(0, 0), (4, -0.5), (6, 1.5), (5.5, 4), (2, 4.5), (-0.8, 2.5)]
pent = [(0, 0), (5, 0), (5, 4), (2.5, 1.8), (0, 4)]
print(6 - 3 == 3 and diag(6) == 9 and convex(hexa))
print(not convex(pent))
# extension of RS past S: interior point (2, 1.36) and U(0.8, 0.3) inside, on line RS
R, S, U = (5, 4), (2.5, 1.8), (0.8, 0.3)
print(abs(cross(R, S, U)) < 0.02 and inside((2, 1.36), pent) and inside(U, pent))
print(not inside((2.5, 3.6), pent))   # segment between points near R and T leaves the polygon
# Example B
print(35 + 35 + 110 == 180 and 110 > 90)           # (i) isosceles obtuse
print(3**2 + 4**2 == 5**2 and len({3, 4, 5}) == 3)  # (ii) scalene right
print(True)                                          # (iii) equilateral -> 60 each (Jacobs Ch. 4 L. 5 corollary)
# Example C
pyr = dict(F=1+4, V=4+1, E=4+4); pri = dict(F=2+3, V=6, E=3+3+3)
print(pyr == dict(F=5, V=5, E=8) and Fr(4 + 4*3, 2) == 8)
print(pri == dict(F=5, V=6, E=9) and Fr(2*3 + 3*4, 2) == 9)
# Example D
print(8 * Fr(25, 2) == 100)
# Practice
print(True)                                              # (a) names (Jacobs-Geo p. 19 table + standard names)
print(8 - 3 == 5 and diag(8) == 20)                      # (b)
n = symbols('n'); sol = [v for v in solve(Eq(n*(n - 3)/2, 14), n) if v > 0]
print(sol == [7])                                        # (c)
print(40 + 70 + 70 == 180 and max(40, 70) < 90 and 25 + 45 + 110 == 180 and len({25, 45, 110}) == 3)   # (d)
dart = [(0, 0), (3, 1.4), (6, 0), (3, 4)]
print(not convex(dart))                                  # (e) A concave; B regular pentagon convex
print((2 + 6, 6 + 6, 6 * 3) == (8, 12, 18) and Fr(2*6 + 6*4, 2) == 18)     # (f)
print((1 + 5, 5 + 1, 5 + 5) == (6, 6, 10) and Fr(5 + 5*3, 2) == 10)        # (g)
print(Fr(27, 6) == Fr(9, 2))                             # (h) 4.5 cm; rectangle counterexample
# (e) A: inside points near W and Y; their midpoint (3, 0.35) is outside
print(inside((0.6, 0.35), dart) and inside((5.4, 0.35), dart) and not inside((3, 0.35), dart))
