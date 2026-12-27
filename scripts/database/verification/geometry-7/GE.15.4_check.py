# GE.15.4 checks (sympy for exact radicals)
from sympy import sqrt, Rational as R, nsimplify, simplify, N
def eq(a, b): return simplify(a - b) == 0
# Example A
l = sqrt(12**2 + 5**2); L = R(1, 2)*40*l; T = L + 100; V = R(1, 3)*100*12
print('A', l == 13, L == 260, T == 360, V == 400, 4*R(1, 2)*10*13 == 260)
# Example B: hexagon edge 6, lateral edge 10
h = sqrt(10**2 - 6**2); B = 6*sqrt(3)/4*36; V = R(1, 3)*B*h
print('B', h == 8, eq(B, 54*sqrt(3)), eq(V, 144*sqrt(3)), round(float(V), 1) == 249.4,
      eq(sqrt(10**2 - 3**2), sqrt(h**2 + (3*sqrt(3))**2)))
# Example C
area = 180*R(5, 15)**2; small = R(1, 3)*area*5; whole = R(1, 3)*180*15
print('C', area == 20, small == R(100, 3), whole == 900, eq(R(1, 27)*whole, small))
# Example D frustum 8,4,6
V = R(1, 3)*6*(64 + sqrt(64*16) + 16); l = sqrt(6**2 + 2**2); L = R(1, 2)*(32 + 16)*l
print('D', V == 224, eq(l, 2*sqrt(10)), eq(L, 48*sqrt(10)), round(float(L), 1) == 151.8,
      R(1, 3)*64*12 - R(1, 3)*16*6 == 224)
# full height check by similarity: top/bottom = (H-6)/H = 1/2 -> H = 12
print('D H', (12 - 6)/12 == 0.5)
# Practice
print('(a)', R(1, 2)*32*5 == 80, 80 + 64 == 144, sqrt(25 - 16) == 3)
print('(b)', R(1, 3)*24*9 == 72)
l = sqrt(225 + 64); print('(c)', l == 17, R(1, 2)*64*17 == 544, 544 + 256 == 800)
print('(d)', R(270*3, 54) == 15)
r = 6/sqrt(3); h = sqrt(36 - r**2); V = R(1, 3)*9*sqrt(3)*h
print('(e)', eq(4*9*sqrt(3), 36*sqrt(3)), eq(r, 2*sqrt(3)), eq(h, 2*sqrt(6)), eq(V, 18*sqrt(2)), round(float(V), 1) == 25.5)
# (e) independent: regular tetrahedron volume a^3/(6 sqrt2)
print('(e) formula', eq(R(6**3)/(6*sqrt(2)), 18*sqrt(2)))
print('(f)', 72*R(8, 12)**2 == 32)
print('(g)', R(1, 3)*4*(36 + 18 + 9) == 84, R(1, 3)*36*8 - R(1, 3)*9*4 == 84)
l = sqrt(400 + 225); print('(h)', l == 25, R(1, 2)*120*25 == 1500)
