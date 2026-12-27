# GE.15.2 checks
from math import sqrt, isclose
# Example A
hyp = sqrt(6**2 + 8**2); p = 6 + 8 + hyp; L = p*12; B = 0.5*6*8; T = L + 2*B
print('A', hyp == 10, L == 288, B == 24, T == 336, 6*12 + 8*12 + 10*12 == 288)
# Example B
print('B(i)', sqrt(2**2 + 3**2 + 6**2) == 7, isclose(sqrt(13 + 36), 7))
e = 12/sqrt(3); print('B(ii)', isclose(e, 4*sqrt(3)), round(e, 2) == 6.93, isclose(e*sqrt(3), 12))
# Example C: regular hexagon side 4
Bh = 6*(sqrt(3)/4)*16; print('C', 6*4*10 == 240, isclose(Bh, 24*sqrt(3)), isclose(0.5*(2*sqrt(3))*24, Bh), round(240 + 2*Bh, 1) == 323.1)
# Example D: oblique parallelepiped, base 3.75 x 4, lateral edge vector (6,0,8)
import itertools
u = (6, 0, 8); a = (3.75, 0, 0); b = (0, 4, 0)
def cross(x, y): return (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0])
def nrm(x): return sqrt(sum(t*t for t in x))
Lfaces = 2*nrm(cross(a, u)) + 2*nrm(cross(b, u))
# perpendicular cross-section sides: components of a, b perpendicular to u
uu = tuple(t/10 for t in u)
def perp(x):
    d = sum(p*q for p, q in zip(x, uu)); return nrm(tuple(p - d*q for p, q in zip(x, uu)))
print('D', isclose(Lfaces, 140), isclose(perp(a), 3), isclose(perp(b), 4), nrm(u) == 10, u[2] == 8, 10*(3+4+3+4) == 140)
# Practice
print('(a)', 26*3 == 78, 78 + 80 == 158, 2*(40 + 24 + 15) == 158)
print('(b)', sqrt(9 + 16 + 144) == 13)
e = sqrt(150/6); print('(c)', e == 5, round(5*sqrt(3), 1) == 8.7)
print('(d)', sqrt(25 + 144) == 13, 30*10 == 300, 300 + 2*30 == 360)
Bh = 6*(sqrt(3)/4)*4; print('(e)', 12*6 == 72, isclose(Bh, 6*sqrt(3)), round(72 + 2*Bh, 1) == 92.8)
h = sqrt(26**2 - 36 - 64); print('(f)', h == 24)
print('(g)', 12*15 == 180)
ends = 2*0.5*6*4; slopes = 2*5*9; print('(h)', ends == 24, slopes == 90, ends + slopes == 114, sqrt(3**2 + 4**2) == 5, (6+5+5)*9 + 24 - 54 == 114)
