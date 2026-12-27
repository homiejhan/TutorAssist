"""GE.12.4 verification: centroid and orthocenter."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sympy import symbols, solve, sqrt, Rational as Q, Point, Triangle, Line, simplify
from geo import centroid, orthocenter, foot, mid, dist

def H(A, B, C):
    return Triangle(Point(*A), Point(*B), Point(*C)).orthocenter

def G(A, B, C):
    return Triangle(Point(*A), Point(*B), Point(*C)).centroid

out = []
# key figures
A, B, C = (0, 0), (8, 0), (5, 6)
out.append(('key G', G(A, B, C) == Point(Q(13, 3), 2)))
out.append(('key H', H(A, B, C) == Point(5, Q(5, 2))))
# 2:1 proof figure: M, N midpoints of AG, BG; EDNM parallelogram; AM=MG=GD
g = (13/3, 2); D = mid(B, C); E = mid(C, A); M = mid(A, g); N = mid(B, g)
out.append(('EDNM parallelogram', abs((D[0]-E[0]) - (N[0]-M[0])) < 1e-12 and abs((D[1]-E[1]) - (N[1]-M[1])) < 1e-12))
out.append(('AM=MG=GD', abs(dist(A, M) - dist(M, g)) < 1e-12 and abs(dist(M, g) - dist(g, D)) < 1e-12))
# obtuse figure
out.append(('obtuse H', H((0, 0), (6, 0), (Q(15, 2), 3)) == Point(Q(15, 2), Q(-15, 4))))
# Example A
x = symbols('x'); xa = solve(4*x+2 - 2*(3*x-4), x)[0]
out.append(('Ex A', xa == 5 and (4*xa+2, 3*xa-4, 7*xa-2) == (22, 11, 33)))
# Example B
out.append(('Ex B', G((-2, 1), (6, -3), (2, 8)) == Point(2, 2)))
# Example C
out.append(('Ex C', H((0, 0), (9, 0), (3, 6)) == Point(3, 3)))
# (a)
out.append(('(a)', (14/2, 14+7) == (7, 21)))
# (b)
xb = solve(4*x-3 - 3*(x+4), x)[0]
out.append(('(b)', xb == 15 and xb+4 == 19 and 4*xb-3 == 57 and 57-19 == 38))
# (c)
out.append(('(c)', G((1, 4), (7, -2), (1, 7)) == Point(3, 3)))
# (d)
out.append(('(d)', H((0, 0), (10, 0), (4, 6)) == Point(4, 4)))
# (e) right triangle orthocenter at right-angle vertex
out.append(('(e)', H((0, 0), (7, 0), (0, 5)) == Point(0, 0)))
# (f)
g = G((0, 0), (12, 0), (3, 9)); out.append(('(f)', g == Point(5, 3) and simplify(g.distance(Point(3, 9)) - 2*sqrt(10)) == 0))
# (g)
h = H((0, 0), (8, 0), (10, 4)); out.append(('(g)', h == Point(10, -5)))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
