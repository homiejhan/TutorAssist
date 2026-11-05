# GE.10.6 verification: solve each triangle from its givens with coordinates/inverse functions,
# then compare with the rounded answers in the lesson.
import math
d = math.degrees; r = math.radians
s = lambda x: math.sin(r(x)); c = lambda x: math.cos(r(x)); t = lambda x: math.tan(r(x))
R1 = lambda x: round(x, 1)
# Section 1 figure: P(0,4) F(0,0) B(7,0): depression angle at P (from horizontal) = elevation at B
dep = d(math.atan2(4, 7)); elev = d(math.atan2(4, 7))
vecPB = (7, -4); dep2 = -d(math.atan2(vecPB[1], vecPB[0]))
print(abs(dep2 - elev) < 1e-12, R1(elev) == 29.7)
# sin A = 0.6
print(R1(d(math.asin(0.6))) == 36.9)
# Example A: legs 9, 14
A = d(math.atan2(9, 14)); print(R1(A) == 32.7, R1(90 - A) == 57.3, R1(math.hypot(9, 14)) == 16.6, R1(math.hypot(9, 14)*s(A)) == 9.0)
# Example B: AB=20, AC=13; place A(0,0), C(13,0), B(13, sqrt(400-169))
B = (13, math.sqrt(400 - 169)); Aang = d(math.atan2(B[1], 13))
print(R1(Aang) == 49.5, R1(90 - Aang) == 40.5, R1(B[1]) == 15.2, abs(math.dist((0, 0), B) - 20) < 1e-12)
# Example C: A=38, b=22
a = 22*t(38); cc = 22/c(38); print(R1(a) == 17.2, R1(cc) == 27.9, R1(math.hypot(a, 22)) == 27.9)
# Example D: height 35, depression 12
dd = 35/t(12); print(R1(dd) == 164.7, R1(d(math.atan(35/164.7))) == 12.0)
# Mistake box: asin(0.65) and 20 sin 49
print(R1(d(math.asin(0.65))) == 40.5, R1(20*s(49)) == 15.1)
# Practice
print(R1(d(math.asin(0.42))) == 24.8, R1(d(math.atan(2.5))) == 68.2)                    # (a)
A = d(math.atan2(8, 15)); print(R1(A) == 28.1, R1(90 - A) == 61.9)                       # (b)
P = d(math.asin(10/26)); print(R1(P) == 22.6, R1(90 - P) == 67.4, math.sqrt(26**2 - 10**2) == 24)  # (c)
print(R1(30*s(54)) == 24.3, R1(30*c(54)) == 17.6)                                         # (d)
a = 6/t(19); cc = 6/s(19); print(R1(a) == 17.4, R1(cc) == 18.4, abs(math.hypot(6, a) - cc) < 1e-9)  # (e)
print(R1(d(math.asin(15/16))) == 69.6)                                                    # (f)
print(R1(120/t(8.5)) == 802.9)                                                            # (g)
print(R1(1.6 + 25*t(48)) == 29.4)                                                         # (h)
