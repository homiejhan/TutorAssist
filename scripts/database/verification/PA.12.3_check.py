#!/usr/bin/env python3
"""PA.12.3 Area of Trapezoids and Composite Figures — recompute from the statements (shoelace for figures)."""
from fractions import Fraction as F
import math
def shoelace(pts):
    n=len(pts); return abs(sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)))/2
def trap(b1,b2,h): return F(1,2)*(b1+b2)*h

# Example A: bottom 10 top 6 height 4 -> A(0,0) B(10,0) C(8,4) D(2,4)
print(shoelace([(0,0),(10,0),(8,4),(2,4)]) == 32, trap(10,6,4) == 32)
# Example B: 1/2(11+b)(5)=45
print(F(45)*2/5 - 11 == 7)
# Example C: polygon A(0,0) B(10,0) C(10,6) D(5,10) E(0,6)
print(shoelace([(0,0),(10,0),(10,6),(5,10),(0,6)]) == 80, 10*6 + F(1,2)*10*(10-6) == 80)
# Example D: 14*9 - 5*3
print(14*9 - 5*3 == 111)

# Practice
pts=[(0,0),(11,0),(8,4),(0,4)]
print(shoelace(pts) == 38, trap(11,8,4) == 38, math.dist((11,0),(8,4)) == 5)   # (b) leg label 5
print(F(84)/(F(1,2)*(10+14)) == 7)                                     # (c)
print(F(60)*2/8 - 9 == 6)                                              # (d)
pts=[(0,0),(12,0),(12,4),(5,4),(5,9),(0,9)]
print(shoelace(pts) == 73, 12*4 + 5*5 == 73, 12*9 - 7*5 == 73)         # (e)
print(20*12 - 4*4 == 224)                                              # (f)
print(trap(18,12,10) == 150, 150*6 == 900)                             # (g)
