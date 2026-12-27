#!/usr/bin/env python3
"""PA.14.2 Applications of the Pythagorean Theorem — recompute from the statements."""
import math
def hyp(a,b): return math.sqrt(a*a+b*b)
def leg(c,a): return math.sqrt(c*c-a*a)
def dist(p,q): return math.dist(p,q)

print(hyp(5,12) == 13, 25+144 == 169)                                  # Example A
print(2304+729 == 3033, round(hyp(48,27),2) == 55.07, round(hyp(48,27)) == 55, 55**2 == 3025)   # Example B
print(4-(-2) == 6, 9-1 == 8, dist((-2,1),(4,9)) == 10)                 # Example C
print(100-64 == 36, leg(10,8) == 6)                                    # Example D

print(hyp(9,12) == 15, 81+144 == 225)                                  # (a)
print(hyp(8,6) == 10)                                                  # (b)
print(625-49 == 576, leg(25,7) == 24)                                  # (c)
print(7-1 == 6, 10-2 == 8, dist((1,2),(7,10)) == 10)                   # (d)
print(2-(-3) == 5, 5-(-1) == 6, 25+36 == 61, round(dist((-3,-1),(2,5)),1) == 7.8)   # (e)
print(100**2+100**2 == 20000, round(hyp(100,100),1) == 141.4, round(200 - 141.4, 1) == 58.6)   # (f)
print(9+1296 == 1305, round(hyp(3,36),1) == 36.1)                      # (g)
print(1600+900 == 2500, hyp(40,30) == 50)                              # (h)
