"""GE.13.4 verification: circle, sector, segment, annulus areas.
Independent route: Monte Carlo-free numeric integration (polar sums) and sympy exact forms."""
import math
from sympy import pi, sqrt, Rational as Q, solve, symbols, simplify

def sector_numeric(r, deg, n=100000):
    # sum of n thin triangles (polygon approximation), converges to sector area
    th = math.radians(deg) / n
    return n * 0.5 * r * r * math.sin(th)

def segment_numeric(r, deg, n=200000):
    # integrate the region between chord and arc: area = sector - triangle, computed by strips
    th = math.radians(deg)
    d = r * math.cos(th / 2)          # distance from center to chord
    # integrate width of circle cap above the chord: 2*sqrt(r^2 - y^2) for y in [d, r]
    h = (r - d) / n
    return sum(2 * math.sqrt(max(r * r - (d + (k + 0.5) * h) ** 2, 0)) * h for k in range(n))

def close(a, b, tol=1e-4): return abs(a - b) < tol

out = []
Mtab = {6: 2.5980762, 12: 3.0, 24: 3.1058285, 48: 3.1326286, 96: 3.1393502}
out.append(('M table', all(round(n*math.sin(math.pi/n)*math.cos(math.pi/n), 7) == v for n, v in Mtab.items())))
# Example A
out.append(('Ex A (i)', close(sector_numeric(6, 360), 36*math.pi) and round(36*math.pi, 2) == 113.10 and 72 < 36*math.pi < 144))
r = symbols('r', positive=True)
out.append(('Ex A (ii)', solve(2*pi*r - 20*pi, r) == [10] and round(100*math.pi, 2) == 314.16))
# Example B
out.append(('Ex B', close(sector_numeric(10, 72), 20*math.pi) and round(20*math.pi, 2) == 62.83 and close(0.5*(4*math.pi)*10, 20*math.pi)))
# Example C
out.append(('Ex C', close(segment_numeric(6, 60), 6*math.pi - 9*math.sqrt(3), 1e-4) and round(6*math.pi - 9*math.sqrt(3), 2) == 3.26))
# Example D
out.append(('Ex D', close(math.pi*(25-9), 16*math.pi) and round(16*math.pi, 2) == 50.27))
# (a)
out.append(('(a)', round(81*math.pi, 2) == 254.47))
# (b)
out.append(('(b)', solve(pi*r**2 - 49*pi, r) == [7] and round(14*math.pi, 2) == 43.98))
# (c)
out.append(('(c)', close(sector_numeric(8, 135), 24*math.pi) and round(24*math.pi, 2) == 75.40))
# (d)
m = symbols('m'); out.append(('(d)', solve(m/360*pi*36 - 15*pi, m) == [150]))
# (e)
out.append(('(e)', close(segment_numeric(10, 90), 25*math.pi - 50, 1e-4) and round(25*math.pi - 50, 2) == 28.54))
# (f)
out.append(('(f)', round(64 - 16*math.pi, 2) == 13.73))
# (g)
out.append(('(g)', close(math.pi*(6.5**2 - 25), 17.25*math.pi) and round(17.25*math.pi, 2) == 54.19))
# (h)
big, small = 49/8*math.pi, 25/6*math.pi
out.append(('(h)', round(big, 2) == 19.24 and round(small, 2) == 13.09 and simplify(Q(49, 8) - Q(25, 6) - Q(47, 24)) == 0 and round(47/24*math.pi, 2) == 6.15))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
