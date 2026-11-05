# GE.15.5 checks
from sympy import pi, sqrt, Rational as R, simplify, sin, N
def eq(a, b): return simplify(a - b) == 0
def r1(x): return round(float(x), 1)
L = 2*pi*3*10; T = L + 2*pi*9; V = pi*9*10
print('A', eq(L, 60*pi), r1(L) == 188.5, eq(T, 78*pi), r1(T) == 245.0, eq(V, 90*pi), r1(V) == 282.7, eq(2*pi*3*13, T))
r = R(15, 4); print('B', eq(2*pi*r, R(15, 2)*pi), r1(2*pi*r) == 23.6, eq(2*pi*r*10, 75*pi), r1(75*pi) == 235.6)
h = 10*sin(pi/3); V = pi*16*h
print('C', eq(h, 5*sqrt(3)), eq(V, 80*sqrt(3)*pi), r1(V) == 435.3, float(V) < float(pi*160), r1(pi*160) == 502.7)
V = pi*25*20 - pi*16*20; print('D', eq(V, 180*pi), r1(V) == 565.5)
print('(a)', eq(2*pi*5*8, 80*pi), eq(80*pi + 2*pi*25, 130*pi), eq(pi*25*8, 200*pi))
V = pi*36*7; T = 2*pi*6*7 + 2*pi*36; print('(b)', eq(V, 252*pi), r1(V) == 791.7, eq(T, 156*pi), r1(T) == 490.1)
print('(c)', eq(pi*81*10, 810*pi), 18/2 == 9)
print('(d)', R(300, 25) == 12, eq(2*pi*5*12, 120*pi))
print('(e)', R(96, 16) == 6, eq(pi*36*8, 288*pi))
V = pi*9*12; print('(f)', eq(V, 108*pi), r1(V) == 339.3)
V = pi*(25 - 16)*300; print('(g)', eq(V, 2700*pi), r1(V) == 8482.3)
VA, VB = pi*16*12, pi*36*6; TA, TB = 2*pi*4*12 + 2*pi*16, 2*pi*6*6 + 2*pi*36
print('(h)', eq(VA, 192*pi), eq(VB, 216*pi), r1(VB - VA) == 75.4, eq(TA, 128*pi), eq(TB, 144*pi), r1(TB - TA) == 50.3)
