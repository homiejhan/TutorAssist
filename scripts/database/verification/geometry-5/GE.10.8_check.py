# GE.10.8 verification: build SAS triangles in coordinates (distance formula, no Law of Cosines);
# SSS angles from vectors built by circle intersection.
import math
from sympy import cos, pi, sqrt, Rational, simplify
r = math.radians; d = math.degrees
R1 = lambda x: round(x, 1)
def sas_side(p, q, ang):
    """third side of triangle with sides p,q from origin, included angle ang (coordinates)."""
    return math.dist((p, 0), (q*math.cos(r(ang)), q*math.sin(r(ang))))
def angle_at(V, P, Q):
    a = (P[0]-V[0], P[1]-V[1]); b = (Q[0]-V[0], Q[1]-V[1])
    return d(math.atan2(abs(a[0]*b[1] - a[1]*b[0]), a[0]*b[0] + a[1]*b[1]))
def sss(x, y, z):
    """vertices with sides: |P0P1| = x, |P1P2| = y, |P2P0| = z (P2 by circle intersection)."""
    P0, P1 = (0, 0), (x, 0)
    u = (x*x + z*z - y*y) / (2*x); v = math.sqrt(z*z - u*u)
    return P0, P1, (u, v)
# Proof figure: C(0,0) A(7,0) B at 5, 58 deg
print(abs(math.dist((0, 0), (2.6496, 4.2402)) - 5) < 1e-3)
# exact cosines (sympy unit-circle cosine agrees with Gelfand's definition)
print(simplify(cos(2*pi/3) + Rational(1, 2)) == 0, simplify(cos(3*pi/4) + sqrt(2)/2) == 0, simplify(cos(5*pi/6) + sqrt(3)/2) == 0, cos(pi/2) == 0)
# Example A: C at origin, B at (8,0), A at 11 in 37 deg direction
C, B = (0, 0), (8, 0); A = (11*math.cos(r(37)), 11*math.sin(r(37)))
c = math.dist(A, B); print(R1(c) == 6.7, R1(c*c) == 44.4, R1(angle_at(A, B, C)) == 46.2, R1(angle_at(B, A, C)) == 96.8)
print(R1(d(math.asin(min(1, 11*math.sin(r(37))/c)))) == 83.2)  # the wrong sin^-1 answer in the mistakes box
# Example B: sides 7, 9, 13
P = sss(13, 7, 9)  # P0P1 = 13 (c), P1P2 = 7, P2P0 = 9 -> angle at P2 opposite 13
Cang = angle_at(P[2], P[0], P[1]); Aang = angle_at(P[0], P[1], P[2])  # angle at P0 is opposite P1P2 = 7
Bang = angle_at(P[1], P[0], P[2])
print(R1(Cang) == 108.0, R1(Aang) == 30.8, R1(Bang) == 41.2)
# Example C
print(abs(sas_side(5, 8, 120)**2 - 129) < 1e-9, R1(math.sqrt(129)) == 11.4)
# Example D
P, A, B = (0, 0), (420, 0), (365*math.cos(r(72)), 365*math.sin(r(72)))
t = math.dist(A, B); print(R1(t) == 463.6, sorted([R1(angle_at(A, P, B)), R1(angle_at(B, P, A))]) == [48.5, 59.5])
# Practice
print(R1(sas_side(6, 10, 50)) == 7.7)                       # (b)
print(R1(sas_side(4, 9, 128)) == 11.9)                      # (c)
P = sss(7, 5, 8); print(abs(angle_at(P[2], P[0], P[1]) - 60) < 1e-9)   # (d) angle opposite 7
P = sss(9, 4, 6); print(R1(angle_at(P[2], P[0], P[1])) == 127.2)       # (e)
B, C = (0, 0), (12, 0); A = (15*math.cos(r(64)), 15*math.sin(r(64)))  # (f) a = BC = 12, c = BA = 15
b = math.dist(A, C); print(R1(b) == 14.5, R1(angle_at(A, B, C)) == 47.9, R1(angle_at(C, A, B)) == 68.1)
P = sss(15, 10, 11); g = angle_at(P[2], P[0], P[1]); print(g > 90, R1(g) == 91.0)   # (g)
print(R1(sas_side(40, 30, 115)) == 59.3)                    # (h)
