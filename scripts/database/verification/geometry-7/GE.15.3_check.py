# GE.15.3 checks
from fractions import Fraction as Fr
from math import sqrt, isclose
print('key 3x4x2', 3*4*2 == 24)
V = 30*12*16; print('A', V == 5760, Fr(V, 1728) == Fr(10, 3), Fr(5, 2)*1*Fr(4, 3) == Fr(10, 3))
B = Fr(1, 2)*(4 + 2)*Fr(3, 2); print('B', B == Fr(9, 2), B*10 == 45, Fr(3, 4)*4*Fr(3, 2)*10 == 45)
# C: oblique prism edge vector (5,0,12): length 13, altitude 12
print('C', sqrt(5**2 + 12**2) == 13, 25*12 == 300, isclose(25*12/13*13, 300))
# D: pentagon area by shoelace
pts = [(0, 0), (8, 0), (8, 5), (4, 8), (0, 5)]
area = abs(sum(pts[i][0]*pts[(i+1) % 5][1] - pts[(i+1) % 5][0]*pts[i][1] for i in range(5)))/2
print('D', area == 52, area*10 == 520, 8*5*10 + 0.5*8*3*10 == 520)
print('(a)', 7*4*2.5 == 70)
e = sqrt(96/6); print('(b)', e == 4, e**3 == 64)
hgt = sqrt(13**2 - 5**2); print('(c)', hgt == 12, 0.5*10*hgt*9 == 540)
Bh = 6*sqrt(3)/4*4; print('(d)', isclose(Bh*5, 30*sqrt(3)), round(30*sqrt(3), 1) == 52.0)
print('(e)', 18*8 == 144)
print('(f)', isclose(500*0.004, 2), isclose(8.5*11*2, 187))
print('(g)', 6*4*1.5 == 36, round(36/27, 2) == 1.33)
pool = [(0, 3), (25, 3), (25, 0), (0, 2)]
pa = abs(sum(pool[i][0]*pool[(i+1) % 4][1] - pool[(i+1) % 4][0]*pool[i][1] for i in range(4)))/2
print('(h)', pa == 50, pa*10 == 500, 500*1000 == 500000, 25*10*2 == 500)
# D figure (redrawn): depth 10 drawn at half scale along 60 degrees -> offset (2.5, 4.33);
# the back-left eave P7 = P5 + offset must sit well clear of the front peak P4 = (4, 8)
from math import hypot, cos, sin, radians
off = (2.5, 4.33)
P7 = (0 + off[0], 5 + off[1])
print('D fig', isclose(hypot(*off), 5, rel_tol=1e-3), isclose(off[0], 5*cos(radians(60)), rel_tol=1e-3),
      isclose(off[1], 5*sin(radians(60)), rel_tol=1e-3), hypot(P7[0] - 4, P7[1] - 8) > 1.5)
