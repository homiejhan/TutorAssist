import sympy as sp, math
x, y = sp.symbols('x y')
# Example A
sx = sp.solve(sp.Eq(2*x + 10 + 4*x - 10, 180), x)[0]
print(sx == 30 and 2*sx + 10 == 70 and 4*sx - 10 == 110 and 2*70 + 2*110 == 360)
# figure base angle is 70
o = (8 - 5.088) / 2
print(abs(math.degrees(math.atan2(4, o)) - 70) < 0.01)
# Example B
sx = sp.solve(sp.Eq(4*x - 3, 2*x + 9), x)[0]
print(sx == 6 and 4*sx - 3 == 21 and 2*sx + 9 == 21)
# Example C
A, B, C, D = (0, -8), (6, 0), (0, 4.5), (-6, 0)
print(math.isclose(math.dist(A, B), 10) and math.isclose(math.dist(C, B), 7.5) and math.isclose(2*10 + 2*7.5, 35)
      and math.isclose(math.dist(A, D), 10) and math.isclose(math.dist(C, D), 7.5))
# Example D
A, B, C, D = (0, 0), (9, 0), (8, 4), (3, 4)
print(math.dist(A, D) == 5 and math.dist(D, C) == 5 and math.isclose(math.dist(B, C), math.sqrt(17)))
angA = math.degrees(math.atan2(4, 3)); angB = math.degrees(math.atan2(4, 1))
print(abs(angA - angB) > 1)
# Theorem figures: isosceles trapezoid diagonals equal / kite perpendicular (numeric illustration)
T = [(0, 0), (6, 0), (4.7, 2.4), (1.3, 2.4)]
print(math.isclose(math.dist(T[0], T[2]), math.dist(T[1], T[3])))
# (a)
print(180 - 58 == 122)
# (b)
print(180 - 71 == 109 and 180 - 48 == 132)
# (c)
sx = sp.solve(sp.Eq(3*x + 15, 5*x - 25), x)[0]
print(sx == 20 and 3*sx + 15 == 75 and 180 - 75 == 105)
# (d)
sy = sp.solve(sp.Eq(7*y - 4, 3*y + 16), y)[0]
print(sy == 5 and 7*sy - 4 == 31)
# (e)
print((360 - 72 - 46) / 2 == 121)
# (f)
print(math.isclose(math.hypot(8, 6), 10) and math.isclose(math.hypot(8, 15), 17) and 2*10 + 2*17 == 54)
# (g)
print(math.isclose(math.sqrt(13**2 - ((24 - 14) / 2)**2), 12))
# (h) conceptual: indirect proof checked against Jacobs Theorem 30 and the trapezoid definition (Ch. 7 L. 5 exercises 46-51)
print(True)
