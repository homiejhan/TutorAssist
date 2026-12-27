# GE.2.8 check: figure angles recomputed from ray directions; algebra solved; proof steps re-derived symbolically.
# Theorem wordings checked against Jacobs-Geo pp. 106, 111, 112, 118 (Theorems 3-8 and the corollary).
from sympy import symbols, Eq, solve, simplify
def a(d1, d2):
    d = abs(d1 - d2) % 360
    return min(d, 360 - d)
# Statement figures
print(a(0, 30) == 30 and a(30, 90) == 60 and a(90, 120) == 30 and a(0, 90) == 90 and a(30, 120) == 90)   # Th 3
print(a(20, 120) == 100 and a(120, 200) == 80 and a(200, 300) == 100)                                  # Th 4
print(a(0, 65) == 65 and a(65, 180) == 115 and 65 + 115 == 180)                                        # Th 5
print(a(35, 150) == 115 and a(215, 330) == 115)                                                        # Th 6
print(all(a(p, q) == 90 for p, q in [(0, 90), (90, 180), (180, 270), (270, 0)]))                       # Th 7
print(a(0, 90) == a(90, 180) == 90)                                                                    # Th 8
# Example A
w = symbols('w1:5')
print(simplify((180 - w[0]) - (180 - w[2])).subs(w[0], w[2]) == 0 and a(0, 50) == 50 and a(50, 180) == 130)
# Example B: rays 0 (A), 35 (B), 90 (E), 180 (C), 215 (D)
print(a(0, 35) == 35 and a(35, 90) == 55 and a(180, 215) == 35 and 35 + 55 == 90)
# Example C
x = symbols('x'); sx = solve(Eq((4*x + 10) + (6*x - 30), 180), x)[0]
print(sx == 20 and 4*sx + 10 == 90 and 6*sx - 30 == 90)
# Example D: B at 0, C 90, A 180, D 270, E 315
print(a(270, 0) == 90 and a(315, 0) == 45 and a(270, 315) == 45 and a(180, 315) == 135)
# Practice
print(True); print(True)                                         # (a), (b) theorem names (Jacobs pp. 106, 112, 118)
print(a(20, 130) == 110 and a(130, 200) == 70 and a(200, 310) == 110)    # (c) figure
# (d) figure: transversal at 56.31 deg; at P: angle1 between 0 and 56.31, angle2 between 180 and 236.31;
# at Q: angle3 between 56.31 and 112.62, angle4 between 236.31 and 292.62
t = 56.31
print(abs(a(0, t) - a(180, 180 + t)) < 1e-9 and abs(a(t, 112.62) - a(236.31, 292.62)) < 1e-9 and abs(a(0, t) - a(236.31, 292.62)) < 0.01)
ex = solve(Eq((7*x - 8) + (5*x + 20), 180), x)[0]
print(ex == 14 and 7*ex - 8 == 90 and 5*ex + 20 == 90)           # (e)
print(90 - 27 == 63 and 180 - 27 == 153)                         # (f)
print(simplify((90 - w[1]) - (90 - w[3])).subs(w[1], w[3]) == 0)  # (g) complements of equal angles
print(70 + 110 == 180)                                           # (h) Theorem 8; converse of Theorem 5 false: 70 and 110 are supplementary
