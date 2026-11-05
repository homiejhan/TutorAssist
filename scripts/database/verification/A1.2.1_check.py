"""A1.2.1 Solving Multi-Step Equations — re-solve every equation from its statement with sympy."""
from sympy import symbols, Eq, solve, Rational as R, nsimplify

x, y, n, m, k, w, t, a, c = symbols('x y n m k w t a c')

def sol(eq, var):
    s = solve(eq, var)
    return s[0] if len(s) == 1 else s

# Key idea: Holt's 3.95c + 19.95 = 63.40 -> 11
print(sol(Eq(R('3.95')*c + R('19.95'), R('63.40')), c) == 11)
# gold box: 12(n/4 + 2/3) = 12*5/6 -> 3n + 8 = 10
print((12*(n/4 + R(2,3))).expand() == 3*n + 8 and 12*R(5,6) == 10)
# Example A
print(sol(Eq(5*x + 7 - 9*x, 19), x) == -3)
# Example B
print(sol(Eq(8 - 3*(2*y - 5), 29), y) == -1)
# Example C
print(sol(Eq(n/4 + R(2,3), R(5,6)), n) == R(2,3))
print(R(2,3)/4 == R(1,6) and R(1,6) + R(2,3) == R(5,6))
# Example D
mD = sol(Eq(R('0.4')*m - R('1.25'), R('2.35')), m)
print(mD == 9 and 2*mD + 1 == 19 and R('0.4')*9 - R('1.25') == R('2.35'))
# Common mistakes: -6y = 6 -> y = -1
print(sol(Eq(-6*y, 6), y) == -1)

# Practice
print(sol(Eq(3*x - 8 + 5*x, 32), x) == 5)
print(sol(Eq(7 - 2*(k + 4), 15), k) == -8)
print(sol(Eq(4*(y - 3) + 2*y, 18), y) == 5)
print(sol(Eq(w/5 - R(1,2), R(3,10)), w) == 4)
print(sol(Eq(R(2,3)*t + 4, R(1,6)), t) == -R(23,4))
print(sol(Eq(R('1.2')*x - R('3.5'), R('0.7')), x) == R('3.5'))
aG = sol(Eq(5*a + 9, -6), a)
print(aG == -3 and 3*aG - 2 == -11)
tH = sol(Eq(R('24.50') + R('0.15')*t, R('33.20')), t)
print(tH == 58 and R('0.15')*58 == R('8.70'))
