"""A1.10.2 Adding and Subtracting Radical Expressions — recompute every result from the problem statement."""
from sympy import sqrt, symbols, simplify, N

x, y = symbols('x y', positive=True)

def same(lhs, rhs):
    return simplify(lhs - rhs) == 0

def approx(expr, places):
    return round(float(N(expr)), places)

# Example A
print(same(7*sqrt(5) + 2*sqrt(5) - sqrt(5), 8*sqrt(5)), approx(8*sqrt(5), 2) == 17.89)
# Example B
print(same(sqrt(50) + sqrt(32), 9*sqrt(2)), approx(9*sqrt(2), 3) == 12.728)
print(same(sqrt(75) - sqrt(12), 3*sqrt(3)), approx(3*sqrt(3), 3) == 5.196)
# Example C
print(same(sqrt(20) + sqrt(45) - sqrt(8), 5*sqrt(5) - 2*sqrt(2)), approx(5*sqrt(5) - 2*sqrt(2), 3) == 8.352)
# Example D
P = sqrt(9*x) + sqrt(4*x) + sqrt(x)
print(same(P, 6*sqrt(x)), approx(P.subs(x, 2), 2) == 8.49, approx(sqrt(18) + sqrt(8) + sqrt(2), 3) == 8.485)
# Mistakes box
print(sqrt(9) + sqrt(16) == 7, sqrt(25) == 5, same(sqrt(8) + sqrt(18), 5*sqrt(2)))

# Practice
print(same(4*sqrt(3) + 9*sqrt(3), 13*sqrt(3)))                               # (a)
print(same(6*sqrt(11) - sqrt(11), 5*sqrt(11)))                               # (b)
print(same(sqrt(40) + sqrt(90), 5*sqrt(10)), approx(sqrt(40), 3) == 6.325, approx(sqrt(90), 3) == 9.487, approx(sqrt(10), 3) == 3.162)  # (c)
print(same(sqrt(48) - sqrt(27), sqrt(3)), approx(sqrt(3), 3) == 1.732)       # (d)
print(same(2*sqrt(45) + sqrt(80) - sqrt(20), 8*sqrt(5)), approx(8*sqrt(5), 3) == 17.889)  # (e)
print(same(sqrt(49*y) - sqrt(16*y) + sqrt(y), 4*sqrt(y)))                    # (f)
g = sqrt(24) + sqrt(54) - sqrt(12)
print(same(g, 5*sqrt(6) - 2*sqrt(3)), approx(g, 3) == 8.783)                 # (g)
h = sqrt(28) + sqrt(63) + sqrt(112)
print(same(h, 9*sqrt(7)), approx(h, 2) == 23.81, [approx(sqrt(v), 3) for v in (28, 63, 112)] == [5.292, 7.937, 10.583], round(5.292 + 7.937 + 10.583, 3) == 23.812, approx(sqrt(7), 5) == 2.64575)  # (h)
