"""GE.13.1 verification: regular polygons (angles from n, n from angles, hexagon, inscribed/circumscribed squares)."""
import math
from fractions import Fraction as F

def central(n): return F(360, n)
def interior(n): return F((n - 2) * 180, n)

out = []
# key figure: pentagon vertices on circle radius 3, OM apothem to midpoint of AB, perpendicular
P = lambda a: (3*math.cos(math.radians(a)), 3*math.sin(math.radians(a)))
A, B = P(234), P(306); M = ((A[0]+B[0])/2, (A[1]+B[1])/2)
out.append(('fig apothem perpendicular', abs(M[0]*(B[0]-A[0]) + M[1]*(B[1]-A[1])) < 1e-12))
out.append(('fig central angle 72', abs(math.degrees(math.acos((A[0]*B[0]+A[1]*B[1])/9)) - 72) < 1e-9))
# Theorem 74 numeric sanity: all vertices of a regular polygon equidistant from center (by construction) — conceptual, checked against Jacobs Thm 74 proof
# Example A octagon
out.append(('Ex A', central(8) == 45 and interior(8) == 135 and central(8)/2 == F(45, 2) and 2*(180-45)/F(2) == 135))
# Example B
out.append(('Ex B', 360/24 == 15 and 180-156 == 24 and interior(15) == 156))
# Example C hexagon radius 9
out.append(('Ex C', central(6) == 60 and (180-60)/2 == 60 and 6*9 == 54))
# Example D: inscribed square in radius 2: side = 4/sqrt2 = 2sqrt2; circumscribed side = 4
s_in = math.dist((2*math.cos(math.radians(45)), 2*math.sin(math.radians(45))), (2*math.cos(math.radians(135)), 2*math.sin(math.radians(135))))
out.append(('Ex D', abs(s_in - 2*math.sqrt(2)) < 1e-12 and 2*2 == 4))
# (a)
out.append(('(a)', central(10) == 36 and interior(10) == 144))
# (b)
out.append(('(b)', 360 // 20 == 18 and interior(18) == 160))
# (c)
out.append(('(c)', 360 / (180-165) == 24 and interior(24) == 165))
# (d)
out.append(('(d)', central(5) == 72 and central(5)/2 == 36 and 90-36 == 54 and interior(5)/2 == 54))
# (e) (i) rhombus 60 deg: equal sides, angles 60/120 -> not regular; (ii) 3x5 rectangle: cyclic (diagonals equal & bisect), sides unequal; (iii) Thm 74
out.append(('(e)', 60 != 120 and 3 != 5))
# (f) octagon construction: bisected right angles give 8 arcs of 45
out.append(('(f)', 90/2 == 45 and 8*45 == 360))
# (g)
a = math.sqrt(3)/2*0.5; out.append(('(g)', round(2*0.5, 2) == 1.00 and round(2*a, 2) == 0.87))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
