from fractions import Fraction as F
import math, sympy as sp
r = []
# Example A
h = F(84, 12); r += [h == 7, 2*(12 + h) == 38]
# Example B: polygon area by shoelace from vertices
def shoelace(P):
    return abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
L = [(0,0),(14,0),(14,6),(8,6),(8,10),(0,10)]
r += [shoelace(L) == 116, 14-8 == 6, 10-6 == 4, 14*10 - 6*4 == 116]
# Example C
r += [F(15*12, 9) == 20, 20*32 == 640]
# Example D
r += [sp.sqrt(45) == 3*sp.sqrt(5), round(math.sqrt(45), 2) == 6.71]
# Mistakes: 5 ft^2 = 720; perimeters
r += [5*144 == 720, 2*(6+6) == 24 == 2*(10+2), 14*6 + 8*10 == 164]
# Practice
r += [15*F('6.4') == 96]                        # a
r += [(F(52,4))**2 == 169]                      # b
b = F(117, 9); r += [b == 13, 2*(b+9) == 44]    # c
U = [(0,0),(12,0),(12,9),(8,9),(8,6),(4,6),(4,9),(0,9)]
r += [shoelace(U) == 96, 12-4-4 == 4]           # d
r += [5*144 == 720, F(4500, 10000) == F(45,100)]  # e
r += [sp.sqrt(98) == 7*sp.sqrt(2), round(math.sqrt(98), 1) == 9.9]  # f
# g: congruent triangles (checked against Jacobs Postulate 8) -> each half of 60
r += [F(10*6, 2) == 30]
r += [990*528 == 522720, F(522720, 43560) == 12]  # h
for i, x in enumerate(r): print(i, bool(x))
print(all(r))
