# P1.4.5 Collisions in Two Dimensions - recompute from problem statements.
import math
import numpy as np
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
c, s = (lambda d: math.cos(math.radians(d))), (lambda d: math.sin(math.radians(d)))
K = lambda m, v: 0.5*m*v**2

# Ex A
p = np.array([1200*15, 1500*12.0]); vf = p/2700
print("Ex A", sf3(np.linalg.norm(p), 25456, 1e-4), sf3(math.degrees(math.atan2(p[1], p[0])), 45.0),
      sf3(np.linalg.norm(vf), 9.43), sf3(vf[0], 6.67))
# Ex B
m = 0.17
v1f = 1.5*np.array([c(60), s(60)])
v2 = np.array([3.0, 0]) - v1f
ang2 = math.degrees(math.atan2(-v2[1], v2[0]))
print("Ex B", sf3(v2[0], 2.25), sf3(v2[1], -1.30), sf3(np.linalg.norm(v2), 2.60), sf3(ang2, 30.0),
      sf3(K(m, 3.0), 0.765), abs(K(m, 3.0) - (K(m, 1.5) + K(m, np.linalg.norm(v2)))) < 1e-12, abs(np.dot(v1f, v2)) < 1e-12)
# picture: D = 2.598 at -30 deg, C = 1.5 at 60 deg
print("Ex B fig", sf3(2.598*c(30), 2.25), sf3(2.598*s(30), 1.299), sf3(1.5*c(60), 0.75), sf3(1.5*s(60), 1.299))
# Ex C
v3 = -(1.0*np.array([12, 0]) + 1.0*np.array([0, 9.0]))/2.0
print("Ex C", np.allclose(v3, [-6.0, -4.5]), np.linalg.norm(v3) == 7.5, sf3(math.degrees(math.atan2(-v3[1], -v3[0])), 36.9))

# Practice
p = np.array([2.0*3.0, 1.0*4.0])
print("(a)", sf3(np.linalg.norm(p), 7.21), sf3(np.linalg.norm(p)/3.0, 2.40), sf3(math.degrees(math.atan2(4, 6)), 33.7))
v1f = 3.0*np.array([c(50), s(50)])
v2 = (0.40*np.array([5.0, 0]) - 0.40*v1f)/0.60
print("(b)", sf3(0.40*3.0*c(50), 0.771), sf3(v2[0], 2.05), sf3(0.40*3.0*s(50), 0.919), sf3(v2[1], -1.53),
      sf3(np.linalg.norm(v2), 2.56), sf3(math.degrees(math.atan2(-v2[1], v2[0])), 36.8))
Kf = K(0.40, 3.0) + K(0.60, np.linalg.norm(v2))
print("(c)", K(0.40, 5.0) == 5.0, sf3(K(0.60, np.linalg.norm(v2)), 1.96), sf3(Kf, 3.76), sf3(5.0 - Kf, 1.24))
v3 = -(np.array([-6.0, 0]) + np.array([0, -8.0]))
print("(d)", np.allclose(v3, [6, 8]), np.linalg.norm(v3) == 10, sf3(math.degrees(math.atan2(8, 6)), 53.1))
P = 2600*8.0
print("(e)", P == 20800, sf3(P*c(40), 15934, 1e-4), sf3(P*c(40)/1000, 15.9), sf3(P*s(40), 13370, 1e-4), sf3(P*s(40)/1600, 8.36))
mm, v = 1.0, 1.0
vi = np.linalg.norm([mm*v, mm*v])/(2*mm); vii = np.linalg.norm([2*mm*v, mm*v])/(3*mm)
print("(f)", sf3(vi, 0.707), sf3(vii, 0.745), sf3(math.degrees(math.atan2(1, 2)), 26.6))
print("(g)", sf3(2*1.15*c(30), 1.99, 0.002), sf3(2*1.15**2/2.0**2, 0.661), sf3(2*(2.0/(2*c(30)))**2/4.0, 2/3))
