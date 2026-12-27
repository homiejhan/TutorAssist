# GE.1.5 check: angle measures from protractor coordinates and the algebra items.
from fractions import Fraction as Fr
from sympy import symbols, Eq, solve, Abs
x, y, a, q = symbols('x y a q', real=True)
ang = lambda u, v: abs(u - v)
def cls(m):
    return 'acute' if m < 90 else 'right' if m == 90 else 'obtuse' if m < 180 else 'straight' if m == 180 else '?'

# Example A
A, B, C, D = 15, 60, 105, 170
print(ang(A, B) == 45 and cls(45) == 'acute')
print(ang(A, C) == 90 and cls(90) == 'right')
print(ang(B, D) == 110 and cls(110) == 'obtuse')
print(ang(A, B) == ang(B, C) and ang(A, B) + ang(B, C) == ang(A, C))
# Example B
sx = solve(Eq((3*x + 4) + (5*x - 2), 122), x)[0]
print(sx == 15 and 3*sx + 4 == 49 and 5*sx - 2 == 73)
# Example C
sy = solve(Eq(6*y - 7, 4*y + 9), y)[0]
print(sy == 8 and 6*sy - 7 == 41 == 4*sy + 9 and cls(82) == 'acute')
# Practice
E, F, G, H, J = 0, 35, 90, 140, 180
print(True)  # (a) naming: vertex is the middle letter (Jacobs-Geo p. 13)
print([ang(E, F), ang(F, H), ang(G, J), ang(H, J), ang(E, J)] == [35, 105, 90, 40, 180]
      and [cls(m) for m in (35, 105, 90, 40, 180)] == ['acute', 'obtuse', 'right', 'acute', 'straight'])   # (b)
print(F < G < H and ang(F, G) + ang(G, H) == ang(F, H) == 105)          # (c)
dx = solve(Eq((2*x + 11) + (4*x - 5), 132), x)[0]
print(dx == 21 and 2*dx + 11 == 53 and 4*dx - 5 == 79)                   # (d)
ea = solve(Eq(8*a + 30, 2*(5*a + 3)), a)[0]
print(ea == 12 and 5*ea + 3 == 63 and 8*ea + 30 == 126 and cls(126) == 'obtuse')   # (e)
qs = solve(Eq(Abs(q - 38), 57), q)
print(sorted(qs) == [-19, 95] and [v for v in qs if 0 <= v <= 180] == [95])   # (f)
print(ang(25, 160) == 135 and cls(135) == 'obtuse' and Fr(25 + 160, 2) == Fr(185, 2))   # (g)
# (h) obtuse in (90,180) -> half in (45,90): acute
print(all(cls(Fr(m, 2)) == 'acute' for m in range(91, 180)))
