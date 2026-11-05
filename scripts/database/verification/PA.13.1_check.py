#!/usr/bin/env python3
"""PA.13.1 Volume of Prisms — recompute from the statements with Fractions."""
from fractions import Fraction as F

# Key idea: 3x4x2 box -> 12 per layer, 24 cubes; (1/2)^3 = 1/8
print(3*4 == 12, 3*4*2 == 24, F(1,2)**3 == F(1,8))
# Faces/edges/vertices of an n-gonal prism: F=n+2, E=3n, V=2n (checked against Jacobs-Geo Ch. 15 L. 3 definition of a prism)
for n,(f,e,v) in {3:(5,9,6),4:(6,12,8),5:(7,15,10)}.items():
    print(n+2 == f, 3*n == e, 2*n == v)
# Example A: 8x5x4
print(8*5 == 40, 8*5*4 == 160)
# Example B: legs 6, 8; length 10
print(F(1,2)*6*8 == 24, 24*10 == 240, 6*8*10 == 480)
# Example C: 5/2 * 3/2 * 2/3
print(F(5,2)*F(3,2)*F(2,3) == F(5,2), F('2.5')*F('1.5')*F(2,3) == F(5,2))
# Example D: box 2 x 3/2 x 1 = 3; cube 1/8; 24; 4*3*2
print(2*F(3,2)*1 == 3, 3/F(1,8) == 24, 4*3*2 == 24)

# Practice
print(True)                                   # (a) triangular prism 5/9/6 — see loop above
print(12*7*5 == 420)                          # (b)
print(F('3.5')**3 == F('42.875'))             # (c)
print(F(1,2)*10*4 == 20, 20*9 == 180)         # (d)
print(F(7,4)*2*F(3,2) == F(21,4), F(21,4) == 5 + F(1,4))   # (e)
print(30*20 == 600, F(7200,600) == 12)        # (f)
print(F(10,12) == F(5,6), 6*4*F(5,6) == 20, 24*F(5,6) == 20)    # (g)
print(F(9,12) == F('0.75'))                    # mistakes box: 9 in = 0.75 ft
print(F(1,2)*6*4 == 12, 12*8 == 96)           # (h)
