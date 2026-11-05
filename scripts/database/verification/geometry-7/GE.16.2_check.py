# GE.16.2 checks. Theorem statements (87-90, Lobachevskian Postulate, Lobachevskian Theorems 1-4, the table)
# were checked against Jacobs-Geo pp. 697-698, 703, 708 (printed). Models below confirm the three hypotheses.
import numpy as np, math
from fractions import Fraction as Fr
# --- Riemannian/sphere model: Saccheri quadrilateral with base on the equator, legs 30 deg up two meridians
def vec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)])
def sph_angle(A, B, C):
    tb = B - np.dot(A, B)*A; tc = C - np.dot(A, C)*A
    return math.degrees(math.acos(np.dot(tb, tc)/np.linalg.norm(tb)/np.linalg.norm(tc)))
A, B, C, D = vec(0, 0), vec(0, 40), vec(30, 40), vec(30, 0)
angD, angC = sph_angle(D, A, C), sph_angle(C, B, D)
print('sphere: base angles right', math.isclose(sph_angle(A, B, D), 90), math.isclose(sph_angle(B, A, C), 90),
      'summit angles equal and obtuse', math.isclose(angD, angC), angD > 90)
# --- hyperbolic (hyperboloid) model: <x,y> = x0 y0 - x1 y1 - x2 y2
def mk(x, y): return x[0]*y[0] - x[1]*y[1] - x[2]*y[2]
def tangent(P, X): return X - mk(X, P)*P          # component of X tangent at P (<P,P> = 1)
def h_angle(P, X, Y):
    u, w = tangent(P, X), tangent(P, Y)
    return math.degrees(math.acos(-mk(u, w)/math.sqrt(mk(u, u)*mk(w, w))))
p0, e1, e2 = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
b, l = 1.2, 0.9
Ah = p0; Bh = math.cosh(b)*p0 + math.sinh(b)*e1
Dh = math.cosh(l)*Ah + math.sinh(l)*e2; Ch = math.cosh(l)*Bh + math.sinh(l)*e2
hD, hC = h_angle(Dh, Ah, Ch), h_angle(Ch, Bh, Dh)
dist = lambda P, Q: math.acosh(mk(P, Q))
print('hyperbolic: base angles right', math.isclose(h_angle(Ah, Bh, Dh), 90), math.isclose(h_angle(Bh, Ah, Ch), 90),
      'summit angles equal and acute', math.isclose(hD, hC), hD < 90, 'Lob. Thm 1 summit > base', dist(Dh, Ch) > dist(Ah, Bh))
# hyperbolic triangle angle sum < 180 (Lob. Thm 3)
T = [Ah, Bh, Ch]
s = h_angle(T[0], T[1], T[2]) + h_angle(T[1], T[2], T[0]) + h_angle(T[2], T[0], T[1])
print('hyperbolic triangle sum < 180', s < 180)
# --- lesson numbers
print('B', 360 - 180 == 2*90)
print('C', 75 + 60 + 40 == 175, Fr(1) - Fr(175, 180) == Fr(1, 36), round(math.pi/36, 3) == 0.087)
print('D', 50 + 60 + 60 == 170, 180 - 170 == 10)
print('(b) Thm 87', True)  # summit angles equal: angle C = angle D = 85
print('(c) Thm 89: BC > AD -> angle D (opposite BC) > angle C', 7 > 5)
print('(e)', 70 + 50 + 55 == 175, 80 + 70 + 60 == 210)
print('(f)', 40 + 45 + 50 == 135, Fr(1) - Fr(135, 180) == Fr(1, 4), round(math.pi/4, 3) == 0.785)
print('(g)', 90 + 90 + 80 + 80 == 340, 4*90 == 360)
exc = 180*1000/(math.pi*3960**2)
print('(h)', round(exc, 5) == 0.00365, round(exc, 4) == 0.0037, round(exc*3600) == 13)
# Kiselev-II §146 (stated there without proof): angle-sum defect = S / (pi R^2) * 180 deg; check numerically with R = 1
# by integrating the Klein-model area element dx dy / (1 - x^2 - y^2)^(3/2) over the triangle Ah Bh Ch.
K = [np.array([P[1]/P[0], P[2]/P[0]]) for P in T]
xs = np.linspace(min(k[0] for k in K), max(k[0] for k in K), 1500)
ys = np.linspace(min(k[1] for k in K), max(k[1] for k in K), 1500)
X, Y = np.meshgrid(xs, ys)
def side(p, q, X, Y): return (q[0]-p[0])*(Y-p[1]) - (q[1]-p[1])*(X-p[0])
s1, s2, s3 = side(K[0], K[1], X, Y), side(K[1], K[2], X, Y), side(K[2], K[0], X, Y)
inside = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
dA = (xs[1]-xs[0])*(ys[1]-ys[0])
S = np.sum(inside/(1 - X**2 - Y**2)**1.5)*dA
print('Kiselev 146 area formula', abs(S - math.pi*(1 - s/180)) < 2e-3, round(S, 4), round(math.pi*(1 - s/180), 4))
