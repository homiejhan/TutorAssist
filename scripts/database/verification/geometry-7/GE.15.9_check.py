# GE.15.9 checks
from sympy import pi, sqrt, Rational as R, simplify, root
def eq(a, b): return simplify(a - b) == 0
def pyr(a, h):  # regular square pyramid: (V, total area)
    l = sqrt(h**2 + (R(a, 2))**2); return R(1, 3)*a*a*h, a*a + R(1, 2)*4*a*l
Vs, As = pyr(6, 4); Vl, Al = pyr(9, 6)
print('A', Vs == 48, As == 96, Vl == 162, Al == 216, eq(48*R(3, 2)**3, 162), eq(R(216)/R(9, 4), 96), sqrt(16 + 9) == 5, sqrt(36 + R(81, 4)) == R(15, 2))
k = root(R(250, 54), 3); print('B', eq(k, R(5, 3)), 3*R(5, 3) == 5, eq(k**2, R(25, 9)), R(54, 9) == 6, eq(pi*25*10, 250*pi))
print('C', 3**2 == 9, 3**3 == 27)
def box(l, w, h): return l*w*h, 2*(l*w + w*h + l*h)
print('D', box(4, 3, 2) == (24, 52), box(8, 3, 2) == (48, 92), box(8, 6, 4) == (192, 208), 24*8 == 192, 52*4 == 208)
print('(a)', R(2, 5)**2 == R(4, 25), R(2, 5)**3 == R(8, 125))
print('(b)', eq(96*pi*R(3, 2)**3, 324*pi))
k = sqrt(R(72, 50)); print('(c)', k == R(6, 5), 250*k**3 == 432)
k = root(R(54, 16), 3); print('(d)', eq(k, R(3, 2)), eq(10*k, 15), eq(k**2, R(9, 4)))
k = root(R(1, 8), 3); print('(e)', eq(k, R(1, 2)), eq(k**2, R(1, 4)))
V0 = pi*9*10
print('(f)', eq(pi*9*30/V0, 3), eq(pi*81*10/V0, 9), eq(pi*81*30/V0, 27), R(9, 3) == R(30, 10))
print('(g)', box(R(3), R(2), R(3, 2)) == (9, 27), box(6, 4, 3) == (72, 108), 72*R(1, 8) == 9, 108*R(1, 4) == 27)
print('(h)', 30*144 == 4320, R(4320, 1000) == R(432, 100), 2*12**3 == 3456)
