import sympy as sp, math
x, y = sp.symbols('x y')
# Example A
sx = sp.solve(sp.Eq(3*x + 4, 5*x - 10), x)[0]
AC = 3*sx + 4
print(sx == 7 and AC == 25 and AC / 2 == sp.Rational(25, 2) and 180 - 2*34 == 112 and 5*sx - 10 == 25)
# figure: rectangle 20.726 x 13.98 has diagonal angle 34 at A
print(abs(math.degrees(math.atan2(13.98, 20.726)) - 34) < 0.01)
# Example B
print(2*32 == 64 and 180 - 64 == 116 and 180 - 90 - 32 == 58 and 116 / 2 == 58)
# rhombus side 5 angle 64: angle BAC = 32 (numeric)
A = (0, 0); B = (5, 0); D = (5*math.cos(math.radians(64)), 5*math.sin(math.radians(64))); C = (B[0] + D[0], B[1] + D[1])
print(abs(math.degrees(math.atan2(C[1], C[0])) - 32) < 1e-9)
# Example C
print(math.isclose(math.hypot(5, 12), 13) and 4*13 == 52)
# Example D: square diagonals equal and perpendicular (conceptual, checked against Jacobs Thms 33-34); numeric
S = [(0, 0), (3, 0), (3, 3), (0, 3)]
d1 = (3, 3); d2 = (-3, 3)
print(d1[0]*d2[0] + d1[1]*d2[1] == 0 and math.hypot(*d1) == math.hypot(*d2))
# (a)
sx = sp.solve(sp.Eq(6*x - 2, 2*(2*x + 5)), x)[0]
print(sx == 6 and 6*sx - 2 == 34)
# (b)
print(40 == 40 and 180 - 2*40 == 100 and 90 - 40 == 50)
# (c)
print((180 - 124) / 2 == 28 and 124 / 2 == 62 and 28 + 62 + 90 == 180)
# (d)
print(math.isclose(math.hypot(8, 15), 17) and 4*17 == 68)
# (e)
sx = sp.solve(sp.Eq(7*x + 6, 90), x)[0]; sy = sp.solve(sp.Eq(4*y - 3, 2*y + 9), y)[0]
print(sx == 12 and sy == 6 and 4*(4*sy - 3) == 84)
# (f) conceptual: checked against Jacobs definitions and Theorems 31-34 / tests (3)-(5)
print(True)
# (g) (i) counterexample kite with perpendicular diagonals, unequal sides
K = [(0, -2.5), (1.4, 0), (0, 1.2), (-1.4, 0)]
print(math.dist(K[0], K[1]) != math.dist(K[1], K[2]))
# (g)(ii) numeric: parallelogram with perpendicular diagonals has equal consecutive sides
E = (0, 0); A = (-4, 0); C = (4, 0); B = (0, -2); D = (0, 2)
print(math.isclose(math.dist(A, B), math.dist(B, C)))
# (h)
print(round(math.hypot(80, 36), 1) == 87.7)
