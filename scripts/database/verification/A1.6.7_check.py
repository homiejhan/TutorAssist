"""A1.6.7 Solving Systems of Linear Inequalities — recompute every example and answer-key claim."""
from sympy import symbols, Rational, solve, Eq
x, y = symbols("x y")


def sat(pt, ineqs):
    return [bool(f(*pt)) for f in ineqs]


R = []
# Example A
A1 = [lambda a, b: b > a - 2, lambda a, b: b <= -a + 4]
R.append(("Ex A (1,2) yes", sat((1, 2), A1) == [True, True]))
A2 = [lambda a, b: b >= 2*a - 5, lambda a, b: b < a - 3]
R.append(("Ex A (3,0) fails first", sat((3, 0), A2)[0] is False))
R.append(("Ex A (3,0) fails second too", sat((3, 0), A2)[1] is False))
# Example B
B = [lambda a, b: 2*a + b <= 4, lambda a, b: b > a - 3]
R.append(("Ex B solved form", solve(Eq(2*x + y, 4), y)[0] == -2*x + 4))
R.append(("Ex B crossing (7/3,-2/3)", solve([Eq(y, -2*x + 4), Eq(y, x - 3)], [x, y]) == {x: Rational(7, 3), y: -Rational(2, 3)}))
R.append(("Ex B (0,0),(−2,2) in", all(sat((0, 0), B)) and all(sat((-2, 2), B))))
R.append(("Ex B (2,2) out (first fails only)", sat((2, 2), B) == [False, True] and -2*2 + 4 == 0))
R.append(("Ex B (0,-5) out (second fails)", sat((0, -5), B) == [True, False]))
# Example C
C1 = [lambda a, b: b < 2*a - 1, lambda a, b: b > 2*a + 3]
R.append(("Ex C(i) no solution (sample grid)", not any(all(sat((i/2, j/2), C1)) for i in range(-40, 41) for j in range(-40, 41))))
C2 = [lambda a, b: b >= a - 2, lambda a, b: b < a + 2]
R.append(("Ex C(ii) origin in; on solid line in; on dashed out", all(sat((0, 0), C2)) and all(sat((0, -2), C2)) and not all(sat((0, 2), C2))))
C3 = [lambda a, b: b <= -a + 1, lambda a, b: b <= -a + 4]
R.append(("Ex C(iii) same as first (sample grid)", all((all(sat((i/2, j/2), C3)) == bool(j/2 <= -i/2 + 1)) for i in range(-40, 41) for j in range(-40, 41))))
# Example D
D = [lambda a, b: a >= 10, lambda a, b: b >= 5, lambda a, b: 2*a + 3*b >= 60]
R.append(("Ex D line intercepts (0,20),(30,0)", solve(Eq(3*y, 60), y)[0] == 20 and solve(Eq(2*x, 60), x)[0] == 30))
R.append(("Ex D solved form", solve(Eq(2*x + 3*y, 60), y)[0] == -Rational(2, 3)*x + 20))
R.append(("Ex D (15,10) ok, 2*15+3*10=60", all(sat((15, 10), D)) and 2*15 + 3*10 == 60))
R.append(("Ex D (20,12) ok, 76", all(sat((20, 12), D)) and 2*20 + 3*12 == 76))
# Practice
R.append(("(a) yes", all(sat((0, 0), [lambda a, b: b < -a + 3, lambda a, b: b > a - 2]))))
R.append(("(b) one passes one fails", sat((2, 3), [lambda a, b: b >= 3*a - 4, lambda a, b: b < -a + 3]) == [True, False]))
c = [lambda a, b: b <= a + 1, lambda a, b: b > -2*a + 1]
R.append(("(c) cross (0,1)", solve([Eq(y, x + 1), Eq(y, -2*x + 1)], [x, y]) == {x: 0, y: 1}))
R.append(("(c) in: (2,0),(3,2)", all(sat((2, 0), c)) and all(sat((3, 2), c))))
R.append(("(c) out: (0,0),(-3,0)", not all(sat((0, 0), c)) and not all(sat((-3, 0), c))))
d = [lambda a, b: 3*a + 2*b >= 6, lambda a, b: b < 4]
R.append(("(d) solved form & pts", solve(Eq(3*x + 2*y, 6), y)[0] == -Rational(3, 2)*x + 3 and 3*2 + 0 == 6))
R.append(("(d) in: (2,2),(4,0)", all(sat((2, 2), d)) and all(sat((4, 0), d)) and 3*2 + 2*2 == 10))
R.append(("(d) out: (0,0),(0,5)", not all(sat((0, 0), d)) and not all(sat((0, 5), d))))
e = [lambda a, b: b > 3*a + 2, lambda a, b: b < 3*a - 1]
R.append(("(e) no solution (grid)", not any(all(sat((i/2, j/2), e)) for i in range(-40, 41) for j in range(-40, 41))))
f = [lambda a, b: b <= -a + 5, lambda a, b: b >= -a - 1]
R.append(("(f) strip incl. both lines", all(sat((0, 5), f)) and all(sat((0, -1), f)) and all(sat((0, 2), f)) and not all(sat((0, 6), f)) and not all(sat((0, -2), f))))
g = [lambda a, b: b < 2*a + 3, lambda a, b: b < 2*a - 2]
R.append(("(g) same as y<2x-2 (grid)", all((all(sat((i/2, j/2), g)) == bool(j/2 < 2*(i/2) - 2)) for i in range(-40, 41) for j in range(-40, 41))))
h = [lambda a, b: a + b <= 20, lambda a, b: 15*a + 12*b >= 210, lambda a, b: a >= 0, lambda a, b: b >= 0]
R.append(("(h) intercepts (0,17.5),(14,0)", solve(Eq(12*y, 210), y)[0] == Rational(35, 2) and solve(Eq(15*x, 210), x)[0] == 14))
R.append(("(h) (10,10): 270", all(sat((10, 10), h)) and 15*10 + 12*10 == 270))
R.append(("(h) (14,2): 234", all(sat((14, 2), h)) and 15*14 + 12*2 == 234 and 14 + 2 == 16))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
