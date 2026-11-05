# GE.10.7 verification: build triangles in coordinates (ASA/AAS by intersecting rays, SAS directly),
# measure sides and areas (shoelace) independently of the Law of Sines.
import math
from sympy import sin, pi, sqrt, Rational, simplify
r = math.radians; d = math.degrees
R1 = lambda x: round(x, 1)
def shoelace(P):
    return abs(sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))) / 2
def sas(p, q, ang):  # sides p, q from origin with included angle
    return [(0, 0), (p, 0), (q*math.cos(r(ang)), q*math.sin(r(ang)))]
def asa(base, A, B):  # A at origin, B at (base,0); rays at angles A and 180-B
    tA, tB = math.tan(r(A)), math.tan(r(180 - B))
    x = (tB*base) / (tB - tA); y = tA*x
    return (0, 0), (base, 0), (x, y)
# Section 1 figures: acute B is 4.5 from C at 62 deg; obtuse B is 4 from C with interior angle 125
print(abs(math.dist((6, 0), (3.8874, 3.9733)) - 4.5) < 1e-3)
A, C, B = (0, 0), (5, 0), (7.2943, 3.2766)
v1 = (A[0]-C[0], A[1]-C[1]); v2 = (B[0]-C[0], B[1]-C[1])
print(abs(d(math.acos((v1[0]*v2[0] + v1[1]*v2[1]) / (math.hypot(*v1)*math.hypot(*v2)))) - 125) < 1e-3)
# exact sines (sympy uses the unit-circle sine, which agrees with Gelfand's definition)
print(simplify(sin(5*pi/6) - Rational(1, 2)) == 0, simplify(sin(2*pi/3) - sqrt(3)/2) == 0, sin(pi/2) == 1, simplify(sin(3*pi/4) - sqrt(2)/2) == 0)
# Example A
print(R1(shoelace(sas(14, 11, 38))) == 47.4)
# Example B
print(abs(shoelace(sas(10, 6, 135)) - 15*math.sqrt(2)) < 1e-9, R1(15*math.sqrt(2)) == 21.2)
# Example C: AAS A=40 B=65 a=12 -> build with ASA on base c then scale so BC = 12
P = asa(1, 40, 65); k = 12 / math.dist(P[1], P[2])
b = k*math.dist(P[0], P[2]); c = k*1
print(R1(b) == 16.9, R1(c) == 18.0, R1(12/math.sin(r(40))) == 18.7)
# Example D: base 500, P=52, Q=71
Pp, Qq, Bb = asa(500, 52, 71)
print(R1(math.dist(Pp, Bb)) == 563.7, R1(math.dist(Qq, Bb)) == 469.8, R1(Bb[1]) == 444.2)
# Practice
print(shoelace(sas(9, 16, 30)) - 36 < 1e-9)                                  # (b)
print(R1(shoelace(sas(7, 12, 112))) == 38.9)                                  # (c)
P = asa(1, 48, 55); k = 20 / 1                                                # (d): A=48, B=55, c=20 (AB)
print(R1(k*math.dist(P[1], P[2])) == 15.3, R1(k*math.dist(P[0], P[2])) == 16.8)
P = asa(15, 33, 102)                                                           # (e)
print(R1(math.dist(P[1], P[2])) == 11.6, R1(math.dist(P[0], P[2])) == 20.7)
x = 10 / math.sin(r(40)); print(R1(x) == 15.6, abs(shoelace(sas(10, x, 40)) - 50) < 1e-9)  # (f)
P = asa(1, 30, 60); print(abs(math.dist(P[0], P[2]) / math.dist(P[1], P[2]) - math.sqrt(3)) < 1e-9)  # (g) b/a
P = asa(8, 43, 61); print(R1(math.dist(P[0], P[2])) == 7.2)                   # (h)
