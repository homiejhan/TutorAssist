#!/usr/bin/env python3
"""PA.13.3 Surface Area of Prisms and Cylinders — recompute from the statements."""
from decimal import Decimal as D
from fractions import Fraction as F
import math
PI = D('3.14')
def S_box(l,w,h): return 2*(l*w + l*h + w*h)
def S_cyl_coef(r,h): return 2*F(r)**2 + 2*F(r)*F(h)   # coefficient of pi

# Example A: 5x3x2 -> 62; 2B+Ph: B=15, P=16, h=2
print(S_box(5,3,2) == 62, 2*15 + 16*2 == 62)
# Example B: legs 3,4 hyp 5 (check), length 6 -> 2*6 + 12*6 = 84; faces 6+6+18+24+30
print(3**2+4**2 == 5**2, 2*F(1,2)*3*4 + (3+4+5)*6 == 84, 6+6+18+24+30 == 84)
# Example C: r=2, h=5 -> 8pi + 20pi = 28pi, 87.92
print(S_cyl_coef(2,5) == 28, 2*4 == 8, 2*2*5 == 20, PI*28 == D('87.92'))
# Example D: open barrel r=3, h=10: 9pi + 60pi = 69pi ~ 216.66; closed 78pi
print(9 + 60 == 69, PI*69 == D('216.66'), S_cyl_coef(3,10) == 78)

# Practice
print(S_box(6,4,3) == 108)                                       # (a)
print(5**2+12**2 == 13**2, 2*F(1,2)*5*12 + (5+12+13)*10 == 360)  # (c)
print(S_cyl_coef(3,8) == 66, PI*66 == D('207.24'))               # (d)
# (f) net: faces B C G F = 8x4, A B F E = 3x4, F G J I = 8x3, I J L K = 8x4, K L N M = 8x3, C D H G = 3x4 -> box 8x4x3
pts=dict(A=(-3,0),B=(0,0),C=(8,0),D=(11,0),E=(-3,4),F=(0,4),G=(8,4),H=(11,4),I=(0,7),J=(8,7),K=(0,11),L=(8,11),M=(0,14),N=(8,14))
def area(names):
    p=[pts[n] for n in names]; n=len(p)
    return abs(sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n)))/2
faces=[area("BCGF"),area("ABFE"),area("CDHG"),area("FGJI"),area("IJLK"),area("KLNM")]
print(sum(faces) == 136, S_box(8,4,3) == 136, sorted(faces) == [12,12,24,24,32,32])
print(S_box(10,6,4) == 248, 248 - 60 == 188)                      # (g)
print(2*4*11 == 88, PI*88 == D('276.32'))                         # (h)
