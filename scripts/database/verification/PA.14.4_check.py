#!/usr/bin/env python3
"""PA.14.4 Rotations and Dilations — recompute images with rotation matrices and scalar multiplication (independent of the stated rules)."""
import math
from fractions import Fraction as F
def rot(deg):
    c, s = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
    return lambda p: (c*p[0] - s*p[1], s*p[0] + c*p[1])
def dil(k): return lambda p: (k*p[0], k*p[1])
def apply(f, pts): return [f(p) for p in pts]

# rules in the key idea box, tested against the matrix
print(rot(90)((1,0)) == (0,1), rot(180)((1,0)) == (-1,0), rot(270)((1,0)) == (0,-1))
for x,y in [(2,1),(5,3),(-3,4)]:
    print(rot(90)((x,y)) == (-y,x), rot(180)((x,y)) == (-x,-y), rot(270)((x,y)) == (y,-x))
# Example A
tri=[(2,1),(5,1),(5,3)]
print(apply(rot(90), tri) == [(-1,2),(-1,5),(-3,5)], 1+25 == 26 == 25+1, math.dist((-1,2),(-1,5)) == 3)
# Example B
print(apply(rot(180), tri) == [(-2,-1),(-5,-1),(-5,-3)], apply(rot(270), tri) == [(1,-2),(1,-5),(3,-5)], rot(90)((-2,-1)) == (1,-2))
# Example C
print(apply(dil(2), [(1,1),(3,1),(1,2)]) == [(2,2),(6,2),(2,4)], math.dist((2,2),(6,2)) == 4)
# Example D
print(apply(dil(F(1,2)), [(4,2),(8,2),(8,6),(2,6)]) == [(2,1),(4,1),(4,3),(1,3)], F(1,3)*3 == 1, F(1,3)*6 == 2)

# Practice
print(apply(rot(90), [(1,2),(4,2),(4,5)]) == [(-2,1),(-2,4),(-5,4)])            # (a)
print(apply(rot(180), [(1,2),(4,2),(4,5)]) == [(-1,-2),(-4,-2),(-4,-5)])        # (b)
print(apply(rot(270), [(-3,1),(-1,1),(-1,4)]) == [(1,3),(1,1),(4,1)])           # (c)
print(apply(dil(3), [(0,0),(2,1),(1,3)]) == [(0,0),(6,3),(3,9)])                # (d)
print(F(8,2) == 4 == F(20,5), 4 > 1)                                            # (f)
print(4*1.5 == 6, 4*6 == 24, 6**2 == 36, 1.5**2*16 == 36)                       # (g)
print(all(rot(90)(rot(90)(p)) == rot(180)(p) for p in [(2,1),(-3,4),(0,5)]))    # (h)
