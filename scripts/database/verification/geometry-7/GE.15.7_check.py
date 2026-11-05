# GE.15.7 checks
from sympy import pi, sqrt, Rational as R, simplify, integrate, symbols
def eq(a, b): return simplify(a - b) == 0
def r1(x): return round(float(x), 1)
r, d = symbols('r d', positive=True)
# Cavalieri derivation: integral of ball slices equals cylinder minus two cones
ball = integrate(pi*(r**2 - d**2), (d, -r, r))
print('key Cavalieri', eq(ball, pi*r**2*2*r - 2*R(1, 3)*pi*r**2*r), eq(ball, R(4, 3)*pi*r**3))
print('key area from V', eq(3*R(4, 3)*pi*r**3/r, 4*pi*r**2))
A = 4*pi*36; V = R(4, 3)*pi*216
print('A', eq(A, 144*pi), r1(A) == 452.4, eq(V, 288*pi), r1(V) == 904.8, eq(R(1, 3)*6*A, V))
x = sqrt(169 - 25); print('B', x == 12, r1(144*pi) == 452.4, r1(169*pi) == 530.9)
rr = sqrt(100*pi/(4*pi)); V = R(4, 3)*pi*rr**3
print('C', rr == 5, eq(V, R(500, 3)*pi), r1(V) == 523.6)
V = pi*16*15 + R(2, 3)*pi*64; S = 2*pi*4*15 + 2*pi*16
print('D', eq(V, R(848, 3)*pi), r1(V) == 888.0, eq(S, 152*pi), r1(S) == 477.5, eq(4*pi*16/2, 32*pi))
print('(a)', eq(4*pi*81, 324*pi), eq(R(4, 3)*pi*729, 972*pi))
print('(b)', eq(4*pi*25, 100*pi), r1(100*pi) == 314.2, r1(R(500, 3)*pi) == 523.6)
print('(c)', R(36*3, 4) == 27, eq(4*pi*9, 36*pi))
print('(d)', sqrt(100 - 36) == 8, r1(64*pi) == 201.1)
print('(e)', sqrt(144 + 25) == 13, eq(4*pi*169, 676*pi))
print('(f)', eq(R(2, 3)*pi*216, 144*pi), r1(144*pi) == 452.4, eq(2*pi*36 + pi*36, 108*pi), r1(108*pi) == 339.3)
print('(g)', sqrt(100 + 576) == 26, 26 - 10 == 16)
can = pi*16*8; bl = R(4, 3)*pi*64
print('(h)', eq(can, 128*pi), eq(bl, R(256, 3)*pi), simplify((can - bl)/can) == R(1, 3), eq(4*pi*16, 2*pi*4*8))
