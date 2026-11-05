#!/usr/bin/env python3
"""PA.14.3 Translations and Reflections — recompute image coordinates from the stated rules."""
import math
def T(a,b): return lambda p: (p[0]+a, p[1]+b)
def Rx(p): return (p[0], -p[1])
def Ry(p): return (-p[0], p[1])
def apply(f, pts): return [f(p) for p in pts]
def rule_from(pre, img):
    d=[(q[0]-p[0], q[1]-p[1]) for p,q in zip(pre,img)]
    return d[0] if all(x==d[0] for x in d) else None

# Example A
print(apply(T(-5,2), [(1,1),(4,1),(2,4)]) == [(-4,3),(-1,3),(-3,6)], math.dist((-4,3),(-1,3)) == 3 == math.dist((1,1),(4,1)))
# Example B
print(apply(Rx, [(1,1),(5,1),(4,4),(2,3)]) == [(1,-1),(5,-1),(4,-4),(2,-3)])
# Example C
print(apply(Ry, [(-2,1),(-5,1),(-3,4)]) == [(2,1),(5,1),(3,4)], math.dist((2,1),(5,1)) == 3)
# Example D
print(rule_from([(2,3),(5,3),(3,7)], [(6,1),(9,1),(7,5)]) == (4,-2), Ry((3,-2)) == (-3,-2))

# Practice
print(apply(T(2,3), [(0,0),(3,1),(1,4)]) == [(2,3),(5,4),(3,7)])                       # (a)
print(apply(T(4,-6), [(-3,5),(-1,5),(-1,2),(-3,2)]) == [(1,-1),(3,-1),(3,-4),(1,-4)])  # (b)
print(apply(Rx, [(2,1),(6,1),(4,5)]) == [(2,-1),(6,-1),(4,-5)])                        # (c)
print(apply(Ry, [(-1,-2),(-4,-2),(-4,-6)]) == [(1,-2),(4,-2),(4,-6)])                  # (d)
print(Ry((4,-3)) == (-4,-3), Rx((4,-3)) == (4,3))                                      # (f)
print(rule_from([(2,2),(6,2),(5,5)], [(-4,1),(0,1),(-1,4)]) == (-6,-1))                # (g)
img = apply(Ry, [(1,1),(7,1),(7,4),(1,4)])
def shoelace(p):
    n=len(p); return abs(sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n)))/2
print(img == [(-1,1),(-7,1),(-7,4),(-1,4)], shoelace(img) == 18 == shoelace([(1,1),(7,1),(7,4),(1,4)]))   # (h)
