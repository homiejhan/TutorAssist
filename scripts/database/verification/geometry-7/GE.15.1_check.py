# GE.15.1 checks: every example result and answer-key value recomputed from the statements.
from math import sqrt, pi, isclose

def prism(n): return 2*n, 3*n, n + 2
def pyramid(n): return n + 1, 2*n, n + 1

# Example A
V, E, F = prism(6); print('A hex prism', (V, E, F) == (12, 18, 8) and V - E + F == 2)
# edges by counting sides of faces / 2
print('A hex prism edges by sides', (2*6 + 6*4) // 2 == 18)
V, E, F = pyramid(5); print('A pent pyramid', (V, E, F) == (6, 10, 6) and V - E + F == 2)
# Example B: rectangle length = circumference of radius 3
print('B 6pi', isclose(2*pi*3, 6*pi) and isclose(6*pi, 18.85, abs_tol=0.005))
# Example C: cube edge 4 section ACGE: coordinates
A, C, G, E_ = (0, 0, 0), (4, 4, 0), (4, 4, 4), (0, 0, 4)
d = lambda p, q: sqrt(sum((a - b)**2 for a, b in zip(p, q)))
dot = lambda u, v: sum(a*b for a, b in zip(u, v))
sub = lambda p, q: tuple(a - b for a, b in zip(p, q))
print('C right angle at A', dot(sub(C, A), sub(E_, A)) == 0 and dot(sub(G, C), sub(A, C)) == 0)
print('C sides', isclose(d(A, C), 4*sqrt(2)) and d(A, E_) == 4)
print('C area', isclose(d(A, C)*d(A, E_), 16*sqrt(2)) and isclose(16*sqrt(2), 22.6, abs_tol=0.05))
print('C diagonal = e sqrt3', isclose(d(A, G), 4*sqrt(3)) and isclose(sqrt(48), 4*sqrt(3)))
# Example D: cone radius = far leg, slant = hypotenuse
print('D slant', sqrt(3**2 + 4**2) == 5)

# Practice
V, E, F = prism(8); print('(a)', (V, E, F) == (16, 24, 10) and V - E + F == 2)
n = 16 // 2; V, E, F = pyramid(n); print('(b)', n == 8 and (V, F) == (9, 9) and V - E + F == 2)
print('(c)', 2 + 30 - 12 == 20)
# (d) conceptual: net with 2 hexagons + 6 rectangles = hexagonal prism; circle + sector = cone (checked against Jacobs L6 ex. 54-56, Kiselev §100)
print('(d) faces of hex prism', prism(6)[2] == 2 + 6)
print('(e)', isclose(pi*3**2, 9*pi) and isclose(9*pi, 28.3, abs_tol=0.05) and 2*3*8 == 48)
# (f) square pyramid base 6, height 4; section through apex and midpoints of opposite edges
M1, M2, P = (0, 3, 0), (6, 3, 0), (3, 3, 4)
sides = (d(M1, M2), d(M1, P), d(M2, P))
print('(f) sides', sides == (6.0, 5.0, 5.0), 'area', 0.5*6*4 == 12, 'perim', sum(sides) == 16)
# (g) cube edge 6, corner F=(6,0,6), midpoints of FE, FB, FG
M, N, Pp = (3, 0, 6), (6, 0, 3), (6, 3, 6)
s3 = (d(M, N), d(N, Pp), d(Pp, M))
print('(g) equilateral', all(isclose(x, 3*sqrt(2)) for x in s3), 'perim', isclose(sum(s3), 9*sqrt(2)) and isclose(9*sqrt(2), 12.7, abs_tol=0.05))
# (h) rectangle 2 by 5: about 5-side r=2 h=5; about 2-side r=5 h=2; diameters 4 and 10
print('(h)', (2*2, 2*5) == (4, 10))
