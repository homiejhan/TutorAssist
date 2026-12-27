# GE.1.2 check: every example and answer recomputed from the problem statement.
from sympy import symbols, Eq, solve, Abs, Rational
x, y, z, n, k = symbols('x y z n k', real=True)
d = lambda a, b: abs(a - b)
between = lambda a, b, c: a < b < c or a > b > c

# Example A
P, Q, R, S = -5, -1, 4, 9
print((d(P, Q), d(Q, R), d(R, S), d(Q, S)) == (4, 5, 5, 10))
print(between(Q, R, S) and d(Q, R) + d(R, S) == d(Q, S))
print(not between(Q, P, S) and d(Q, P) + d(P, S) == 18)
# Example B
sx = solve(Eq((2*x + 3) + (4*x - 5), 34), x)[0]
print(sx == 6 and 2*sx + 3 == 15 and 4*sx - 5 == 19)
print(abs(15/34 - 0.441176) < 1e-6)   # figure placement of K
# Example C
sy = solve(Eq(5*y - 4, 3*y + 8), y)[0]
print(sy == 6 and 5*sy - 4 == 26 and 3*sy + 8 == 26)
# Example D
print(sorted(solve(Eq(Abs(n - 3), 7), n)) == [-4, 10])
# Practice
D_, E_, F_, G_ = -6, -2, 3, 8
print((d(D_, E_), d(E_, F_), d(F_, G_), d(D_, G_)) == (4, 5, 5, 14))           # (a)
print([p for p in (E_, F_) if between(D_, p, G_)] == [E_, F_] and d(E_, F_) + d(F_, G_) == d(E_, G_) == 10)  # (b)
cx = solve(Eq((3*x - 1) + (x + 6), 37), x)[0]
print(cx == 8 and 3*cx - 1 == 23 and cx + 6 == 14)                              # (c)
dx = solve(Eq((2*x + 1) + 13, 5*x - 4), x)[0]
print(dx == 6 and 5*dx - 4 == 26 and 2*dx + 1 == 13)                            # (d)
ez = solve(Eq(7*z - 9, 4*z + 6), z)[0]
print(ez == 5 and 7*ez - 9 == 26 == 4*ez + 6)                                   # (e)
print(sorted(solve(Eq(Abs(k + 3), Rational(17, 2)), k)) == [Rational(-23, 2), Rational(11, 2)])  # (f)
print(85 - 47 == 38 and 112 - 85 == 27 and 38 + 27 == 112 - 47 and between(47, 85, 112))       # (g)
# (h) X=0, Y=12, Z in {7,-7} with |Z-12|=5
zs = [c for c in (7, -7) if abs(c - 12) == 5]
print(zs == [7] and between(0, 7, 12))
