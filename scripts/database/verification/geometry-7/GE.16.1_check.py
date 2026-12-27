# GE.16.1 checks: arc lengths, spherical angles via tangent vectors, areas via Girard/Kiselev and numerically
import numpy as np, math
from fractions import Fraction as Fr
def arc(theta_deg, R): return theta_deg/360*2*math.pi*R
def vec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)])
def central(p, q): return math.degrees(math.acos(np.clip(np.dot(p, q), -1, 1)))
def sph_angle(A, B, C):  # angle at A between great arcs AB and AC
    tb = B - np.dot(A, B)*A; tc = C - np.dot(A, C)*A
    return math.degrees(math.acos(np.dot(tb, tc)/np.linalg.norm(tb)/np.linalg.norm(tc)))
def tri_area_numeric(A, B, C, R, n=400000):  # Monte Carlo-free: use L'Huilier-free exact via angles check below
    a, b, c = sph_angle(A, B, C), sph_angle(B, C, A), sph_angle(C, A, B)
    return a + b + c, (a + b + c - 180)/180*math.pi*R**2
# independent area: Van Oosterom–Strackee solid angle formula
def tri_area_solid(A, B, C, R):
    num = abs(np.dot(A, np.cross(B, C))); den = 1 + np.dot(A, B) + np.dot(B, C) + np.dot(C, A)
    return 2*math.atan2(num, den)*R**2
P, Q = vec(30, 0), vec(-45, 0)
print('A', round(central(P, Q), 9) == 75, math.isclose(arc(75, 3960), 1650*math.pi), round(arc(75, 3960)) == 5184, round(arc(90, 3960)) == 6220)
N, A, B = vec(90, 0), vec(0, 0), vec(0, 90)
s, S = tri_area_numeric(N, A, B, 6)
print('B', round(s, 9) == 270, math.isclose(arc(90, 6), 3*math.pi), math.isclose(S, 18*math.pi), math.isclose(tri_area_solid(N, A, B, 6), 18*math.pi))
# C: two meridians perpendicular to the equator meet at the poles
m1, m2 = np.array([0, 1, 0]), np.array([-math.sin(math.radians(40)), math.cos(math.radians(40)), 0])  # plane normals
inter = np.cross(m1, m2); inter /= np.linalg.norm(inter)
print('C', np.allclose(abs(inter), [0, 0, 1]), math.isclose(sph_angle(vec(0, 0), vec(90, 0), vec(0, 90)), 90))
print('D', 100 + 60 + 50 - 180 == 30, math.isclose(30/180*math.pi*36, 6*math.pi), round(6*math.pi, 1) == 18.8, Fr(1, 3)*Fr(1, 8) == Fr(1, 24), math.isclose(4*math.pi*36/24, 6*math.pi))
# (a): a circle of latitude is a great circle only if its plane passes through the center (distance R*sin(lat) = 0)
print('(a)', math.isclose(math.sin(math.radians(0)), 0), not math.isclose(math.sin(math.radians(65)), 0, abs_tol=1e-9))
print('(b)', math.isclose(arc(60, 30), 10*math.pi), round(10*math.pi, 1) == 31.4)
print('(c)', round(central(vec(20, 0), vec(50, 0)), 9) == 30, math.isclose(arc(30, 3960), 660*math.pi), round(660*math.pi, 1) == 2073.5)
N, A, B = vec(90, 0), vec(0, 0), vec(0, 20)
s, S = tri_area_numeric(N, A, B, 3)
print('(e)', round(s, 9) == 200, math.isclose(S, math.pi), math.isclose(tri_area_solid(N, A, B, 3), math.pi), math.isclose(2*math.pi*9/18, math.pi), round(math.pi, 1) == 3.1)
print('(f)', math.isclose(45/360*4*math.pi*16, 8*math.pi), round(8*math.pi, 1) == 25.1)
# (g) icosahedron projected: angle at a vertex of a projected face
phi = (1 + 5**0.5)/2
V = [np.array(p, float) for a in (-1, 1) for b in (-phi, phi) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
V = [v/np.linalg.norm(v) for v in V]
# find a face: three mutually nearest vertices
d = lambda i, j: np.linalg.norm(V[i] - V[j]); emin = min(d(i, j) for i in range(12) for j in range(i))
face = next((i, j, k) for i in range(12) for j in range(i) for k in range(j) if all(math.isclose(x, emin) for x in (d(i, j), d(j, k), d(i, k))))
A, B, C = (V[t] for t in face)
ang = sph_angle(A, B, C)
print('(g)', round(ang, 6) == 72, math.isclose(tri_area_solid(A, B, C, 1)*20, 4*math.pi), math.isclose(36/180*math.pi, math.pi/5))
N, A, B = vec(90, 0), vec(0, 0), vec(0, 60)
s, _ = tri_area_numeric(N, A, B, 1)
tot = arc(90, 3960)*2 + arc(60, 3960)
print('(h)', round(s, 9) == 240, math.isclose(tot, 5280*math.pi), round(tot, 1) == 16587.6)
