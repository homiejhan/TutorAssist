"""GE.12.3 verification: angle bisectors and the incenter."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sympy import symbols, solve, sqrt, Rational as Q, Point, Triangle, simplify
from geo import angle_at, incenter, foot, dist

def inr(A, B, C):
    t = Triangle(Point(*A), Point(*B), Point(*C)); return t.incenter, t.inradius

out = []
# key figure: I, feet, bisector feet
A, B, C = (0, 0), (8, 0), (2.5, 5)
I = incenter(A, B, C)
out.append(('key I', abs(I[0]-3.0786) < 1e-4 and abs(I[1]-1.9027) < 1e-4))
ds = [dist(I, foot(I, P, Q_)) for P, Q_ in [(A, B), (B, C), (C, A)]]
out.append(('key equal perpendiculars', max(ds)-min(ds) < 1e-12))
# bisector A->A1 halves angle A
A1 = (4.7624, 2.9433)
out.append(('key bisector A', abs(angle_at(B, A, A1) - angle_at(A1, A, C)) < 1e-3))
# Example A
x = symbols('x'); xa = solve(3*x-1-(x+7), x)[0]; out.append(('Ex A', xa == 4 and 3*xa-1 == 11))
# fig A: P on bisector of 56 deg angle, distances equal
Bv, Av, Cv, P = (0, 0), (7, 0), (3.9144, 5.8033), (4.4147, 2.3474)
out.append(('Ex A fig', abs(dist(P, foot(P, Bv, Av)) - dist(P, foot(P, Bv, Cv))) < 1e-3))
# Example B
I, r = inr((0, 0), (8, 0), (8, 15)); out.append(('Ex B', r == 3 and I == Point(5, 3)))
# Example C
Aang = 180-70-50; out.append(('Ex C', Aang == 60 and 180-35-25 == 120 and 90+Aang/2 == 120))
AC = 6*math.sin(math.radians(70))/math.sin(math.radians(50)); Cc = (AC*math.cos(math.radians(60)), AC*math.sin(math.radians(60)))
Ic = incenter((0, 0), (6, 0), Cc); out.append(('Ex C fig BIC', abs(angle_at((6, 0), Ic, Cc) - 120) < 1e-6 and abs(Ic[0]-3.2885) < 1e-4))
# (a)
xa = solve(2*x+5-(4*x-9), x)[0]; out.append(('(a)', xa == 7 and 2*xa+5 == 19))
# (b)
out.append(('(b)', sqrt(10**2-6**2) == 8))
# (c)
Cang = 180-64-72; out.append(('(c)', Cang == 44 and (32, 36, 22) == (64/2, 72/2, Cang/2) and 180-36-22 == 122))
# (d)
I, r = inr((0, 0), (20, 0), (20, 21)); out.append(('(d)', r == 6))
# (e) sides AB=14 BC=15 CA=13
I, r = inr((0, 0), (14, 0), (5, 12)); s = 21
out.append(('(e)', r == 4 and I == Point(6, 4) and (s-15, s-13, s-14) == (6, 8, 7)))
# (f)
I, r = inr((0, 0), (6, 0), (0, 8)); out.append(('(f)', r == 2 and I == Point(2, 2)))
# (g) 10, 10, 12
I, r = inr((0, 0), (12, 0), (6, 8)); out.append(('(g)', r == 3))
# (h) conceptual: incenter interior (checked against Jacobs Theorem 70 proof); sanity on an obtuse triangle
I = incenter((0, 0), (7, 0), (1.4, 1.8))
out.append(('(h) obtuse incenter inside', 0 < I[1] < 1.8))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
