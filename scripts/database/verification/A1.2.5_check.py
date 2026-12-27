"""A1.2.5 Solving Absolute-Value Equations — re-solve each equation from its statement with sympy."""
from sympy import symbols, Eq, solve, Abs, Rational as R, S

x, y, t, k, m, L = symbols('x y t k m L', real=True)

def sols(lhs, rhs, v):
    return sorted(solve(Eq(lhs, rhs), v))

print(sols(3*Abs(x - 4), 15, x) == [-1, 9])                       # Example A
print(sols(Abs(2*x + 1) - 6, 3, x) == [-5, 4])                    # Example B
print(sols(Abs(x - 5) + 2, 2, x) == [5])                          # Example C (one solution)
print(sols(4, Abs(3*x - 2) + 7, x) == [])                         # Example C (no solution)
print(sols(Abs(m - 500), 8, m) == [492, 508])                     # Example D
# gold box: 4|x+2| = 24 -> -8, 4 (Holt's own example, used only as a caution)
print(sols(4*Abs(x + 2), 24, x) == [-8, 4])
# Practice
print(sols(Abs(x), 9, x) == [-9, 9])
print(sols(Abs(x + 6), 2, x) == [-8, -4])
print(sols(5*Abs(y - 1), 20, y) == [-3, 5])
print(sols(Abs(3*t - 7) + 4, 9, t) == [R(2, 3), 4])
print(sols(Abs(2*k + 3) - 1, -1, k) == [-R(3, 2)])
print(sols(7 + Abs(x - 2), 3, x) == [])
print(sols(-2*Abs(4*m + 1), -14, m) == [-2, R(3, 2)])
print(sols(Abs(L - 30), R('0.5'), L) == [R('29.5'), R('30.5')])
