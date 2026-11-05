# GE.1.3 check: midpoints, endpoints and algebra recomputed from each statement.
from fractions import Fraction as Fr
from sympy import symbols, Eq, solve
x, y = symbols('x y')
mid = lambda p, q: (Fr(p[0] + q[0], 2), Fr(p[1] + q[1], 2))
end = lambda m, a: (2 * m[0] - a[0], 2 * m[1] - a[1])

# Example A
print(Fr(-7 + 5, 2) == -1 and abs(-7 - (-1)) == abs(-1 - 5) == 6)
# Example B
print(mid((-3, 4), (5, -2)) == (1, 1))
print((1 - (-3), 1 - 4) == (5 - 1, -2 - 1))     # equal trips
# Example C
B = end((2, -1), (-4, 3))
print(B == (8, -5) and mid((-4, 3), B) == (2, -1))
# Example D
sx = solve(Eq(4*x - 3, 2*x + 9), x)[0]
print(sx == 6 and 4*sx - 3 == 21 == 2*sx + 9 and 2*21 == 42)
# Common mistake numbers
print(Fr(5 - (-3), 2) == 4 and mid((-4, 3), (2, -1)) == (-1, 1))
# Practice
print(Fr(-9 + 4, 2) == Fr(-5, 2))                                   # (a)
print(mid((2, 7), (8, -3)) == (5, 2))                               # (b)
print(mid((-6, -1), (3, 4)) == (Fr(-3, 2), Fr(3, 2)))               # (c)
K = end((-1, 4), (3, 9)); print(K == (-5, -1) and mid((3, 9), K) == (-1, 4))   # (d)
print(2 * 6 - 15 == -3 and Fr(15 - 3, 2) == 6)                      # (e)
fx = solve(Eq(3*x + 5, 7*x - 11), x)[0]
print(fx == 4 and 3*fx + 5 == 17 and 2*17 == 34 and 7*fx - 11 == 17)   # (f)
gy = solve(Eq(6*y + 2, 2*(2*y + 7)), y)[0]
print(gy == 6 and 2*gy + 7 == 19 and 6*gy + 2 == 38)                # (g)
T1 = mid((-4, 10), (12, 2)); T2 = mid((-4, 10), T1)
print(T1 == (4, 6) and T2 == (0, 8))                                # (h)
