"""GE.13.2 verification: side, apothem, perimeter, area of regular polygons.
Independent route: build the polygon's vertices on a circle and use the shoelace formula / vertex distances."""
import math
from sympy import sqrt, sin, cos, tan, pi, nsimplify, simplify, Rational as Q

def poly_from_r(n, r):
    return [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n)) for k in range(n)]

def shoelace(P):
    return abs(sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P))))/2

def measures_from_r(n, r):
    P = poly_from_r(n, r); s = math.dist(P[0], P[1]); a = r*math.cos(math.pi/n)
    return s, a, n*s, shoelace(P)

def r_from_s(n, s): return s/(2*math.sin(math.pi/n))
def r_from_a(n, a): return a/math.cos(math.pi/n)

def close(x, y, tol=1e-9): return abs(x - y) < tol

out = []
# key figure right triangle: legs 3cos36, 3sin36
out.append(('fig legs', close(3*math.cos(math.radians(36)), 2.42705, 1e-5) and close(3*math.sin(math.radians(36)), 1.76336, 1e-5)))
# Example A hexagon side 10
s, a, p, A = measures_from_r(6, r_from_s(6, 10))
out.append(('Ex A', close(a, 5*math.sqrt(3)) and close(p, 60) and close(A, 150*math.sqrt(3)) and round(A, 1) == 259.8))
# Example B triangle apothem 4
r = r_from_a(3, 4); s, a, p, A = measures_from_r(3, r)
out.append(('Ex B', close(r, 8) and close(s, 8*math.sqrt(3)) and close(p, 24*math.sqrt(3)) and close(A, 48*math.sqrt(3)) and round(A, 1) == 83.1))
# Example C pentagon radius 10
s, a, p, A = measures_from_r(5, 10)
out.append(('Ex C', round(s, 2) == 11.76 and round(a, 2) == 8.09 and round(p, 2) == 58.78 and round(A, 2) == 237.76))
# Example D octagon side 6
s, a, p, A = measures_from_r(8, r_from_s(8, 6))
out.append(('Ex D', round(a, 3) == 7.243 and close(A, 72*(1+math.sqrt(2))) and round(A, 2) == 173.82 and simplify(tan(pi/8) - (sqrt(2)-1)) == 0))
# (a) hexagon apothem 6sqrt3
s, a, p, A = measures_from_r(6, r_from_a(6, 6*math.sqrt(3)))
out.append(('(a)', close(s, 12) and close(p, 72) and close(A, 216*math.sqrt(3)) and round(A, 2) == 374.12))
# (b) square apothem 5
r = r_from_a(4, 5); s, a, p, A = measures_from_r(4, r)
out.append(('(b)', close(s, 10) and close(r, 5*math.sqrt(2)) and close(A, 100)))
# (c) triangle radius 12
s, a, p, A = measures_from_r(3, 12)
out.append(('(c)', close(a, 6) and close(s, 12*math.sqrt(3)) and close(p, 36*math.sqrt(3)) and close(A, 108*math.sqrt(3)) and round(A, 2) == 187.06))
# (d) decagon radius 8
s, a, p, A = measures_from_r(10, 8)
out.append(('(d)', round(s, 2) == 4.94 and round(a, 2) == 7.61 and round(p, 2) == 49.44 and round(A, 2) == 188.09 and round(10*math.sin(math.radians(18))*math.cos(math.radians(18)), 4) == 2.9389))
# (e) pentagon side 8
s, a, p, A = measures_from_r(5, r_from_s(5, 8))
out.append(('(e)', round(a, 3) == 5.506 and round(A, 2) == 110.11))
# (f) dodecagon radius 5
s, a, p, A = measures_from_r(12, 5)
out.append(('(f)', round(p, 2) == 31.06 and close(A, 75) and round(2*math.pi*5, 2) == 31.42 and round(math.pi*25, 2) == 78.54
            and simplify(12*sin(pi/12)*cos(pi/12) - 3) == 0))
# (g) octagon side 2.5, $45/m^2
s, a, p, A = measures_from_r(8, r_from_s(8, 2.5))
out.append(('(g)', round(a, 3) == 3.018 and round(A, 2) == 30.18 and round(A*45) == 1358))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
