# GE.15.8 checks: zone area by surface-of-revolution integral; volumes by slicing integrals
from sympy import pi, sqrt, Rational as R, simplify, integrate, symbols, sin, rad, N
def eq(a, b): return simplify(a - b) == 0
def r1(x): return round(float(x), 1)
z, Rr, h = symbols('z R h', positive=True)
# zone area between planes z=a and z=b: surface of revolution of x = sqrt(R^2 - z^2): dA = 2 pi x sqrt(1 + x'^2) dz = 2 pi R dz
def zone(Rv, a, b): return 2*pi*Rv*(b - a)
x = sqrt(Rr**2 - z**2)
ig = 2*pi*x*sqrt(1 + x.diff(z)**2)
print('key zone integrand = 2 pi R', all(abs(float(ig.subs({Rr: 5, z: zz})) - float(2*pi*5)) < 1e-9 for zz in (-4.5, -1, 0, 2.2, 4.9)))
def seg_vol_int(Rv, hv):  # cap of altitude h at the top: slices z from R-h to R
    return integrate(pi*(Rv**2 - z**2), (z, Rv - hv, Rv))
def seg_formula(Rv, hv): return pi*hv**2*(Rv - hv/3)
print('key segment formula', eq(seg_vol_int(Rr, h), seg_formula(Rr, h)))
print('key segment = sector - cone', eq(R(2, 3)*pi*Rr**2*h - R(1, 3)*pi*(2*Rr*h - h**2)*(Rr - h), seg_formula(Rr, h)))
# sector volume = cap segment + cone from center
print('key sector', eq(seg_formula(Rr, h) + R(1, 3)*pi*(2*Rr*h - h**2)*(Rr - h), R(2, 3)*pi*Rr**2*h))
print('key ball', eq(R(2, 3)*pi*Rr**2*(2*Rr), R(4, 3)*pi*Rr**3))
A1 = zone(10, 2, 6); A2 = zone(10, 6, 10)
print('A', eq(A1, 80*pi), r1(A1) == 251.3, eq(A2, 80*pi), eq(R(4, 20)*400*pi, 80*pi))
V = seg_vol_int(5, 2); print('B', eq(V, R(52, 3)*pi), r1(V) == 54.5, eq(zone(5, 3, 5), 20*pi), r1(20*pi) == 62.8,
                             eq(R(2, 3)*pi*25*2 - R(1, 3)*pi*16*3, V), sqrt(25 - 9) == 4)
print('C', eq(R(2, 3)*pi*36*2, 48*pi), r1(48*pi) == 150.8, eq(zone(6, 4, 6)*R(6, 3), 48*pi))
print('D', eq(seg_formula(Rr, Rr), R(2, 3)*pi*Rr**3), eq(R(1, 3)*Rr*4*pi*Rr**2, R(4, 3)*pi*Rr**3))
print('(a)', eq(zone(8, 1, 4), 48*pi), r1(48*pi) == 150.8)
print('(b)', eq(zone(8, -3, 2), 80*pi), r1(80*pi) == 251.3)
V = seg_vol_int(13, 1); print('(c)', eq(zone(13, 12, 13), 26*pi), r1(26*pi) == 81.7, eq(V, R(38, 3)*pi), r1(V) == 39.8)
print('(d)', eq(seg_vol_int(3, 3), 18*pi), eq(zone(3, 0, 3), 18*pi), eq(R(2, 3)*pi*27, 18*pi), eq(2*pi*9, 18*pi))
print('(e)', eq(R(2, 3)*pi*81*3, 162*pi), r1(162*pi) == 508.9)
V = seg_vol_int(3, 1); print('(f)', eq(V, R(8, 3)*pi), r1(V) == 8.4, simplify(V/(R(4, 3)*pi*27)) == R(2, 27), round(2/27*100, 1) == 7.4)
V = integrate(pi*(100 - z**2), (z, 0, 6)); print('(g)', eq(V, 528*pi), r1(V) == 1658.8,
      eq(pi*6**3/6 + pi*(100 + 64)*6/2, 528*pi), eq(R(2000, 3)*pi - R(416, 3)*pi, 528*pi))
f = N(sin(rad(R(234, 10)))); print('(h)', round(float(f), 3) == 0.397, round(float(f)*100, 1) == 39.7)
