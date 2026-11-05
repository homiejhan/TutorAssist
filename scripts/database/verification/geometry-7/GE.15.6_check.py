# GE.15.6 checks
from sympy import pi, sqrt, Rational as R, simplify
def eq(a, b): return simplify(a - b) == 0
def r1(x): return round(float(x), 1)
l = sqrt(25 + 144); L = pi*5*l; T = L + 25*pi; V = R(1, 3)*pi*25*12
print('A', l == 13, eq(L, 65*pi), r1(L) == 204.2, eq(T, 90*pi), r1(T) == 282.7, eq(V, 100*pi), r1(V) == 314.2)
arc = R(135, 360)*2*pi*8; r = arc/(2*pi)
print('B', eq(arc, 6*pi), r == 3, eq(pi*3*8, 24*pi), r1(24*pi) == 75.4, eq(R(135, 360)*pi*64, 24*pi), R(3, 8)*360 == 135)
h = R(400*3, 100); l = sqrt(100 + h**2)
print('C', h == 12, eq(l, 2*sqrt(61)), r1(l) == 15.6, eq(R(1, 3)*pi*100*12, 400*pi))
l = sqrt(16 + 9); L = pi*9*l; V = R(1, 3)*pi*4*(36 + 18 + 9)
print('D', l == 5, eq(L, 45*pi), r1(L) == 141.4, eq(V, 84*pi), r1(V) == 263.9,
      eq(pi*6*10 - pi*3*5, L), eq(R(1, 3)*pi*36*8 - R(1, 3)*pi*9*4, V))
l = sqrt(49 + 576); print('(a)', l == 25, eq(pi*7*25, 175*pi), eq(175*pi + 49*pi, 224*pi), eq(R(1, 3)*pi*49*24, 392*pi))
h = sqrt(169 - 25); print('(b)', h == 12, eq(R(1, 3)*pi*25*12, 100*pi), eq(pi*5*13 + 25*pi, 90*pi))
print('(c)', 48*3/16 == 9)
arc = R(216, 360)*2*pi*10; r = arc/(2*pi); h = sqrt(100 - r**2)
print('(d)', r == 6, h == 8, eq(R(1, 3)*pi*36*8, 96*pi))
r = 15/5; h = sqrt(25 - 9); print('(e)', r == 3, h == 4, eq(R(1, 3)*pi*9*4, 12*pi))
print('(f)', eq(pi*16*9, 144*pi), eq(R(1, 3)*pi*16*9, 48*pi), simplify(144*pi/(48*pi)) == 3)
l = sqrt(16 + 9); print('(g)', l == 5, eq(pi*7*5, 35*pi), eq(R(1, 3)*pi*4*(25 + 10 + 4), 52*pi))
w = R(1, 3)*pi*4*6; cup = R(1, 3)*pi*9*9
print('(h)', eq(w, 8*pi), r1(w) == 25.1, eq(cup, 27*pi), simplify(w/cup) == R(8, 27), R(8, 27) == R(2, 3)**3)
