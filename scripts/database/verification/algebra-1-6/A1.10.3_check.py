"""A1.10.3 Multiplying and Dividing Radical Expressions — recompute every result from the problem statement."""
from sympy import sqrt, symbols, simplify, expand, radsimp, N

x = symbols('x', positive=True)

def same(lhs, rhs):
    return simplify(expand(radsimp(lhs)) - expand(rhs)) == 0

def approx(expr, places):
    return round(float(N(expr)), places)

# Example A
print(same(sqrt(6)*sqrt(8), 4*sqrt(3)), approx(sqrt(6)*sqrt(8), 3) == 6.928)
print(same(3*sqrt(2*x)*5*sqrt(10*x), 30*x*sqrt(5)), approx((3*sqrt(2*x)*5*sqrt(10*x)).subs(x, 1), 2) == 67.08)
# Example B
print(same(sqrt(3)*(sqrt(6) - 2), 3*sqrt(2) - 2*sqrt(3)))
print(same((2 + sqrt(5))*(3 - sqrt(5)), 1 + sqrt(5)), approx((2 + sqrt(5))*(3 - sqrt(5)), 3) == 3.236)
# Example C
print(same((sqrt(x) + 3)**2, x + 6*sqrt(x) + 9), ((sqrt(x) + 3)**2).subs(x, 4) == 25)
print(same((sqrt(7) + sqrt(2))*(sqrt(7) - sqrt(2)), 5))
# Example D
print(same(sqrt(40)/sqrt(5), 2*sqrt(2)))
print(same(6/sqrt(3), 2*sqrt(3)), approx(6/sqrt(3), 3) == 3.464)
print(same(4/(3 + sqrt(7)), 6 - 2*sqrt(7)), approx(4/(3 + sqrt(7)), 3) == 0.708)
# Mistakes box: (3+sqrt7)^2 = 16 + 6 sqrt 7 ; 5/sqrt2 = 5 sqrt2 /2 ; 2 sqrt5 = sqrt 20
print(same((3 + sqrt(7))**2, 16 + 6*sqrt(7)), same(5/sqrt(2), 5*sqrt(2)/2), same(2*sqrt(5), sqrt(20)))

# Practice
print(same(sqrt(3)*sqrt(27), 9))                                                   # (a)
print(same(2*sqrt(6)*5*sqrt(3), 30*sqrt(2)), approx(2*sqrt(6)*5*sqrt(3), 2) == 42.43)  # (b)
print(same(sqrt(5)*(sqrt(10) + sqrt(5)), 5*sqrt(2) + 5))                           # (c)
print(same((4 - sqrt(3))*(2 + sqrt(3)), 5 + 2*sqrt(3)), approx((4 - sqrt(3))*(2 + sqrt(3)), 3) == 8.464)  # (d)
print(same((sqrt(x) - 5)**2, x - 10*sqrt(x) + 25), ((sqrt(x) - 5)**2).subs(x, 9) == 4)  # (e)
print(same(sqrt(72)/sqrt(6), 2*sqrt(3)), same(10/sqrt(5), 2*sqrt(5)))             # (f)
print(same(6/(sqrt(6) + 2), 3*sqrt(6) - 6), approx(6/(sqrt(6) + 2), 3) == 1.348)   # (g)
L = 18/(sqrt(3) + 1)
print(same(L, 9*sqrt(3) - 9), approx(L, 2) == 6.59, expand((sqrt(3) + 1)*(9*sqrt(3) - 9)) == 18)  # (h)
