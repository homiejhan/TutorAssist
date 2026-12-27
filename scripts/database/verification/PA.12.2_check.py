#!/usr/bin/env python3
"""PA.12.2 Area of Parallelograms and Triangles — recompute from the statements (shoelace for figures)."""
from fractions import Fraction as F
import math

def shoelace(pts):
    n=len(pts); return abs(sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)))/2

# Example A: parallelogram A(0,0) B(9,0) C(12,4) D(3,4): base 9, height 4, slanted side 5
print(shoelace([(0,0),(9,0),(12,4),(3,4)]) == 36, math.dist((0,0),(3,4)) == 5)
# Example B: right triangle legs 8, 15 (hyp 17 consistent?)
print(F(1,2)*8*15 == 60, 8**2+15**2 == 17**2)
# Example C: triangle A(0,0) B(6,0) C(9,4): base 6, height 4
print(shoelace([(0,0),(6,0),(9,4)]) == 12)
# Example D: 1/2 * 12 * h = 27
print(F(27)/(F(1,2)*12) == F('4.5'))

# Practice
print(14*6 == 84)                                            # (a)
# (b) parallelogram base 12, height 5 (slanted side 7 unused)
print(12*5 == 60)
# (d) triangle A(0,0) B(8,0) C(11,6): base 8, height 6
print(shoelace([(0,0),(8,0),(11,6)]) == 24)
# (e) legs 7.5, 4, hyp 8.5
print(F(1,2)*F('7.5')*4 == 15, F('7.5')**2 + 16 == F('8.5')**2)
# (f) base 9/2, height 8/3
print(F(1,2)*F(9,2)*F(8,3) == 6)
# (g) 13h = 91
print(F(91,13) == 7)
# (h) 1/2*15*8 = 60; 60/10 = 6 bags
print(F(1,2)*15*8 == 60, math.ceil(60/10) == 6)
