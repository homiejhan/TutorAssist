"""GE.13.3 verification: circumference and arc length. Independent route: numeric integration of arc length
(sum of tiny chords) for arcs, and sympy for exact forms."""
import math
from sympy import pi, Rational as Q, simplify, solve, symbols

def arc_len_numeric(r, deg, n=200000):
    th = math.radians(deg)
    # sum of chords of n tiny equal pieces
    return n * 2 * r * math.sin(th / (2 * n))

def close(a, b, tol=1e-6): return abs(a - b) < tol

out = []
# N table
tab = {6: 3.0, 12: 3.1058285, 24: 3.1326286, 48: 3.1393502, 96: 3.1410320}
out.append(('N table', all(round(n*math.sin(math.pi/n), 7) == v for n, v in tab.items())))
# radian figure: 1 rad = 57.2958 deg
out.append(('1 rad', round(math.degrees(1), 4) == 57.2958))
# Example A
out.append(('Ex A (i)', round(14*math.pi, 2) == 43.98 and close(arc_len_numeric(7, 360), 14*math.pi, 1e-6)))
out.append(('Ex A (ii)', round(25/math.pi, 2) == 7.96 and close(2*math.pi*(25/math.pi), 50)))
# Example B
out.append(('Ex B', close(arc_len_numeric(9, 80), 4*math.pi) and round(4*math.pi, 2) == 12.57))
# Example C
r = symbols('r', positive=True)
out.append(('Ex C (i)', solve(Q(120, 360)*2*pi*r - 10*pi, r) == [15]))
m = 6/(2*math.pi*4)*360
out.append(('Ex C (ii)', 6/4 == 1.5 and round(m, 2) == 85.94 and close(arc_len_numeric(4, m), 6)))
# Example D
turns = 1000/(0.7*math.pi)
out.append(('Ex D', round(turns, 1) == 454.7 and int(turns) == 454 and 454*0.7*math.pi < 1000 < 455*0.7*math.pi))
# (a)
out.append(('(a)', round(15*math.pi, 2) == 47.12 and close(arc_len_numeric(7.5, 360), 15*math.pi)))
# (b)
out.append(('(b)', solve(pi*r - 36*pi, r) == [36]))
# (c)
out.append(('(c)', close(arc_len_numeric(12, 150), 10*math.pi) and round(10*math.pi, 2) == 31.42))
# (d)
out.append(('(d)', solve(Q(45, 360)*2*pi*r - 3*pi, r) == [12]))
# (e)
m = 15/(12*math.pi)*360
out.append(('(e)', 15/6 == 2.5 and round(m, 2) == 143.24 and close(arc_len_numeric(6, m), 15)))
# (f)
out.append(('(f)', round(200 + 64*math.pi, 2) == 401.06 and round(64*math.pi, 2) == 201.06))
# (g)
out.append(('(g)', close(arc_len_numeric(15, 360*20/60), 10*math.pi) and round(10*math.pi, 2) == 31.42))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
