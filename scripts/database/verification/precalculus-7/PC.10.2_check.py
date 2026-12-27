# Independent check: vertices by sympy solve of the boundary equations; inclusion by evaluating every
# inequality at the vertex; region claims by sampling a grid and comparing with the description.
from sympy import *
import itertools
x, y = symbols('x y', real=True)
def verts(eqs):
    return {(s[x], s[y]) for s in solve(eqs, [x, y], dict=True) if s[x].is_real and s[y].is_real}
def sat(ineqs, P): return all(bool(i.subs({x: P[0], y: P[1]})) for i in ineqs)
grid = [(a/4, b/4) for a in range(-48, 49) for b in range(-48, 49)]
out = []
I = [x**2 + y**2 <= 25, y > 2*x - 5]
V = verts([x**2 + y**2 - 25, y - 2*x + 5])
# region description: inside disk; for x<=0 whole disk, for 0<x<4 above line
desc = lambda p: p[0]**2 + p[1]**2 <= 25 and p[1] > 2*p[0] - 5
out.append(("A", V == {(0,-5),(4,3)} and not any(sat(I, v) for v in V) and sat(I, (0,0)) and not sat(I,(4,0))))
I = [y >= x**2 - 3, y <= -x**2 + 2*x + 1]
V = verts([y - x**2 + 3, y + x**2 - 2*x - 1])
out.append(("B", V == {(2,1),(-1,-2)} and all(sat(I, v) for v in V) and sat(I,(0,0))))
I = [4*x**2 + 9*y**2 <= 36, y >= x**2 + 3]
out.append(("C", verts([4*x**2 + 9*y**2 - 36, y - x**2 - 3]) == set() and not any(sat(I, p) for p in grid)
            and all(abs(float(r) - t) < 0.01 for r, t in zip(sorted(solve(9*y**2 + 4*y - 48, y)), [-2.542, 2.098]))))
I = [x**2 + y**2 <= 25, (x-6)**2 + y**2 <= 25]
V = verts([x**2 + y**2 - 25, (x-6)**2 + y**2 - 25])
xs = [p[0] for p in grid if sat(I, p)]
out.append(("D", V == {(3,4),(3,-4)} and all(sat(I, v) for v in V) and min(xs) == 1 and max(xs) == 5))
I = [y < -x**2 + 4*x]
out.append(("a", sat(I, (2, 0)) and not sat(I, (2, 4)) and not sat(I, (2, 5))))
I = [x**2 + y**2 < 9, y >= x**2 - 4]
out.append(("b", sat(I,(1,2)) and not sat(I,(3,-1)) and sat(I,(-2,0))))
I = [y >= x**2 - 2*x - 3, y <= x + 1]
V = verts([y - x**2 + 2*x + 3, y - x - 1])
out.append(("c", V == {(-1,0),(4,5)} and all(sat(I, v) for v in V)))
I = [x**2 + y**2 <= 10, x + y > 2]
V = verts([x**2 + y**2 - 10, x + y - 2])
out.append(("d", V == {(3,-1),(-1,3)} and not any(sat(I, v) for v in V) and not sat(I,(0,0)) and sat(I,(1.5,1.5))))
I = [x**2 + y**2 >= 4, x**2 + y**2 <= 16, y >= 0]
V = verts([x**2 + y**2 - 4, y]) | verts([x**2 + y**2 - 16, y])
out.append(("e", V == {(-4,0),(-2,0),(2,0),(4,0)} and all(sat(I, v) for v in V)))
I = [y > x**2 - 4, y > 2 - x**2]
V = verts([y - x**2 + 4, y - 2 + x**2])
out.append(("f", V == {(-sqrt(3),-1),(sqrt(3),-1)} and not any(sat(I, v) for v in V) and sat(I,(0,100)) and sat(I,(0,1000))))
I = [x**2 + y**2 <= 8, y >= x**2 - 2]
V = verts([x**2 + y**2 - 8, y - x**2 + 2])
out.append(("g", V == {(-2,2),(2,2)} and all(sat(I, v) for v in V)))
I = [x**2 + y**2 <= 100, y < x**2/16 + 2]
V = verts([x**2 + y**2 - 100, y - x**2/16 - 2])
out.append(("h", V == {(-8,6),(8,6)} and not any(sat(I, v) for v in V) and not sat(I,(0,5)) and sat(I,(6,4))))
for k_, v in out: print(k_, v)
