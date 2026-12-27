"""A2.8.1 Parabolas — recompute p, vertex, focus, directrix, latus rectum and derivations from the definition."""
import sympy as sp
from sympy import Rational as R, sqrt, Abs
x, y = sp.symbols('x y', real=True)
res = []

def para_from_vf(vertex, focus):
    """standard form from vertex and focus: returns (axis, h, k, p, directrix)."""
    (h, k), (fx, fy) = vertex, focus
    if fx == h:
        p = fy - k
        return 'v', h, k, p, ('y', k - p)
    p = fx - h
    return 'h', h, k, p, ('x', h - p)

def locus(focus, line_var, line_val):
    """equation from the definition: distance to focus = distance to line."""
    fx, fy = focus
    d_line = Abs(x - line_val) if line_var == 'x' else Abs(y - line_val)
    eq = sp.expand((x - fx)**2 + (y - fy)**2 - d_line**2)
    return eq

# Example A: vertex (1,-2), focus (1,1)
ax, h, k, p, d = para_from_vf((1, -2), (1, 1))
res.append(("ExA", ax == 'v' and p == 3 and d == ('y', -5)))
res.append(("ExA eq/latus", sp.expand(locus((1, 1), 'y', -5) - ((x - 1)**2 - 12*(y + 2))) == 0 and all(((px - 1)**2 - 12*(py + 2)) == 0 for px, py in [(-5, 1), (7, 1)])))
# Example B: (y+3)^2 = -8(x-2)
p = R(-8, 4)
res.append(("ExB", p == -2 and (2 + p, -3) == (0, -3) and 2 - p == 4 and [(0, -3 + 4), (0, -3 - 4)] == [(0, 1), (0, -7)]))
res.append(("ExB point", (1 + 3)**2 == -8*(0 - 2) and sqrt((0 - 0)**2 + (1 + 3)**2) == 4))
# Example C: x^2 + 6x - 4y + 1 = 0 -> (x+3)^2 = 4(y+2)
res.append(("ExC", sp.expand((x + 3)**2 - 4*(y + 2) - (x**2 + 6*x - 4*y + 1)) == 0))
res.append(("ExC a=1/(4p)", sp.solve(sp.Eq((x + 3)**2, 4*(y + 2)), y)[0] == R(1, 4)*(x + 3)**2 - 2))
# Example D: focus (3,1), directrix x = -1
res.append(("ExD", sp.expand(locus((3, 1), 'x', -1) - ((y - 1)**2 - 8*(x - 1))) == 0))
# (a)
res.append(("(a)", R(-12, 4) == -3 and R(6, 4) == R(3, 2)))
# (b) vertex (0,0), directrix x=3 -> p=-3, y^2=-12x ; check with locus focus (-3,0)
res.append(("(b)", sp.expand(locus((-3, 0), 'x', 3) - (y**2 + 12*x)) == 0))
# (c) vertex (-2,3), focus (-2,6)
ax, h, k, p, d = para_from_vf((-2, 3), (-2, 6))
res.append(("(c)", ax == 'v' and p == 3 and sp.expand(locus((-2, 6), 'y', 0) - ((x + 2)**2 - 12*(y - 3))) == 0))
# (d) (x-4)^2 = -2(y+1)
p = R(-2, 4)
res.append(("(d)", p == R(-1, 2) and (4, -1 + p) == (4, R(-3, 2)) and -1 - p == R(-1, 2)))
# (e) y^2 - 10y - 8x + 41 = 0 -> (y-5)^2 = 8(x-2)
res.append(("(e) form", sp.expand((y - 5)**2 - 8*(x - 2) - (y**2 - 10*y - 8*x + 41)) == 0))
res.append(("(e) feats", R(8, 4) == 2 and (2 + 2, 5) == (4, 5) and 2 - 2 == 0 and [(4, 5 - 4), (4, 5 + 4)] == [(4, 1), (4, 9)]))
# (f) focus (2,-1), directrix y=5
res.append(("(f)", sp.expand(locus((2, -1), 'y', 5) - ((x - 2)**2 + 12*(y - 2))) == 0))
# (g) classification: checked against Foerster p. 492 recognition table; parabola y^2 = -4(x-2)
res.append(("(g) parabola form", sp.expand(y**2 + 4*(x - 2) - (y**2 + 4*x - 8)) == 0))
# (h) x^2 = 4py through (1.2, 0.3)
p = R(144, 100) / (4 * R(3, 10))
res.append(("(h)", p == R(6, 5) and 4*p == R(24, 5)))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
