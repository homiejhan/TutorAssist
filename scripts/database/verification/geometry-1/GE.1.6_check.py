# GE.1.6 check: angle pairs recomputed from the given measures and equations.
from sympy import symbols, Eq, solve
x, y, z = symbols('x y z')
# Example A: rays at 0 (C), 90 (E), 120 (B), 180 (A), 300 (D)
dirs = {'C': 0, 'E': 90, 'B': 120, 'A': 180, 'D': 300}
def ang(p, q):
    d = abs(dirs[p] - dirs[q]) % 360
    return min(d, 360 - d)
print(ang('A', 'B') == 60 and ang('C', 'D') == 60)
print(ang('B', 'C') == 120 and ang('A', 'D') == 120)
print(ang('E', 'B') == 30 and ang('E', 'B') + ang('B', 'A') == 90 and ang('E', 'C') == 90)
print(ang('A', 'B') + ang('B', 'C') + ang('C', 'D') + ang('D', 'A') == 360)
# Example B
sx = solve(Eq(x, 2*(180 - x) - 24), x)[0]
print(sx == 112 and 2*(180 - sx) - 24 == sx)
# Example C
cx = solve(Eq(5*x - 18, 3*x + 22), x)[0]
print(cx == 20 and 5*cx - 18 == 82 and 180 - 82 == 98)
print(97 - 15 == 82)   # figure drawn to scale: lines at 15 and 97 degrees
# Example D
dy = solve(Eq((4*y + 15) + (2*y + 3), 180), y)[0]
print(dy == 27 and 4*dy + 15 == 123 and 2*dy + 3 == 57)
# Practice
print(True)   # (a) vertical 1&3, 2&4 by definition (Jacobs-Geo p. 111)
print((180 - 105, 105, 75) == (75, 105, 75) and 125 - 20 == 105)   # (b) figure: angle 1 = 105
print((90 - 37, 180 - 37) == (53, 143))                               # (c)
dx = solve(Eq(x + 4*x, 90), x)[0]; print(dx == 18 and 4*dx == 72)    # (d)
ex = solve(Eq(180 - x, 2*(90 - x) + 30), x)[0]; print(ex == 30 and 180 - ex == 2*(90 - ex) + 30)   # (e)
fx = solve(Eq(7*x - 12, 4*x + 27), x)[0]; print(fx == 13 and 7*fx - 12 == 79 and 180 - 79 == 101)  # (f)
gz = solve(Eq((6*z + 4) + (3*z - 22), 180), z)[0]; print(gz == 22 and 6*gz + 4 == 136 and 3*gz - 22 == 44)  # (g)
print((34, 180 - 34) == (34, 146) and 30 + 60 == 90 != 180)        # (h) adjacent 30 + 60 = 90, not a straight angle
