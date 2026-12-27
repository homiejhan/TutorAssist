# P1.6.6 Motion of Orbiting Satellites — recompute from statements with SI constants
from math import isclose, sqrt, pi
def ok(name, got, want, rel=5e-3):
    print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), "%.5g" % got)
G, ME, RE = 6.67e-11, 5.97e24, 6.37e6
GM = G*ME
# circular-orbit energy derivation numerically: 1/2 m v^2 - GMm/r == -GMm/2r
r = 9e6; v = sqrt(GM/r); ok("E = -GMm/2r", 0.5*v**2 - GM/r, -GM/(2*r))
# A
r = RE + 4.0e5; v = sqrt(GM/r); T = 2*pi*r/v; m = 1000
ok("A r 6.77e6", r, 6.77e6); ok("A v 7.67e3", v, 7.67e3); ok("A T 5.55e3", T, 5.55e3); ok("A T 92.4 min", T/60, 92.4)
ok("A E -2.94e10", -GM*m/(2*r), -2.94e10); ok("A K 2.94e10", 0.5*m*v**2, 2.94e10); ok("A U -5.88e10", -GM*m/r, -5.88e10)
# B: ellipse rp 7e6, ra 2.1e7; vp given 9.24e3 must be consistent with the orbit
rp, ra = 7.0e6, 2.1e7
vp_exact = sqrt(2*GM*ra/(rp*(rp + ra))); ok("B given vp 9.24e3 consistent", vp_exact, 9.24e3)
va = 9.24e3*rp/ra; ok("B va 3.08e3", va, 3.08e3)
ok("B energy perigee -1.42e7", 0.5*9.24e3**2 - GM/rp, -1.42e7); ok("B energy apogee -1.42e7", 0.5*va**2 - GM/ra, -1.42e7)
# graph geometry: a = 14, c = 7, b = sqrt(147); vectors scaled 0.5 per km/s
a_, c_ = (rp + ra)/2/1e6, (ra - rp)/2/1e6
ok("B graph a 14", a_, 14); ok("B graph b 12.124", sqrt(a_**2 - c_**2), 12.124, 1e-4); ok("B graph vp arrow", 0.5*9.24, 4.62); ok("B graph va arrow", 0.5*3.08, 1.54)
# C
ve = sqrt(2*GM/RE); ok("C vesc 1.12e4", ve, 1.12e4)
ve_o = sqrt(2*GM/6.77e6); ok("C vesc orbit 1.08e4", ve_o, 1.085e4); ok("C extra 3.18e3", ve_o - sqrt(GM/6.77e6), 3.18e3)
# (a)
r = 4.22e7; v = sqrt(GM/r); T = 2*pi*r/v; ok("a v 3.07e3", v, 3.07e3); ok("a T 8.63e4", T, 8.63e4); ok("a T 24.0 h", T/3600, 24.0)
# (b)
GMm = 6.67e-11*6.42e23; r = 4.0e6; v = sqrt(GMm/r); T = 2*pi*r/v
ok("b v 3.27e3", v, 3.27e3); ok("b T 7.68e3", T, 7.68e3); ok("b T 2.13 h", T/3600, 2.13)
# (c)
rp, ra = 6.8e6, 2.04e7; va = 3.124e3
ok("c given va consistent", sqrt(2*GM*ra/(rp*(rp + ra)))*rp/ra, 3.124e3, 1e-3)
vp = va*ra/rp; ok("c vp 9.37e3", vp, 9.37e3)
ok("c E perigee -1.46e7", 0.5*vp**2 - GM/rp, -1.46e7); ok("c E apogee -1.46e7", 0.5*va**2 - GM/ra, -1.46e7)
# (d)
ok("d moon vesc 2.37e3", sqrt(2*6.67e-11*7.35e22/1.74e6), 2.37e3)
# (e)
dE = -GM*500/(2*1.4e7) - (-GM*500/(2*7.0e6)); ok("e dE 7.11e9", dE, 7.11e9)
# (f)
r1 = 7e6; r2 = 4*r1
v1, v2 = sqrt(GM/r1), sqrt(GM/r2); ok("f v x1/2", v2/v1, 0.5)
ok("f T x8", (2*pi*r2/v2)/(2*pi*r1/v1), 8); ok("f |E| x1/4", (GM/(2*r2))/(GM/(2*r1)), 0.25)
# (g) ellipse with r_a = 2 r_p: perigee speed from vis-viva, apogee speed from ENERGY (not L), then K ratio
for rp_g in (7.0e6, 1.0e7, 2.5e7):
    ra_g = 2*rp_g
    vp_g = sqrt(GM*(2/rp_g - 2/(rp_g + ra_g)))
    va_g = sqrt(vp_g**2 - 2*GM*(1/rp_g - 1/ra_g))
    print("g rp=%.1e" % rp_g, "L conserved", isclose(vp_g*rp_g, va_g*ra_g, rel_tol=1e-9),
          "vp = 2 va", isclose(vp_g/va_g, 2, rel_tol=1e-9), "Kp/Ka = 4", isclose(vp_g**2/va_g**2, 4, rel_tol=1e-9))
# (h)
vinf = sqrt(12.0e3**2 - ve**2); ok("h vinf 4.36e3", vinf, 4.36e3)
