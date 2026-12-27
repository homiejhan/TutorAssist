"""A1.10.4 Solving Radical Equations — solve every equation from its statement with sympy and compare."""
from sympy import sqrt, symbols, solve, Eq, simplify, expand

x, d = symbols('x d', real=True)

def sols(eq):
    return sorted(solve(eq, x))

# Examples
print(sols(Eq(sqrt(x - 3), 5)) == [28])                       # A
print(sols(Eq(2*sqrt(3*x + 1) - 4, 10)) == [16])              # B
print(sols(Eq(sqrt(x) + 6, 2)) == [], (sqrt(x) + 6).subs(x, 16) == 10)  # C: no solution, 16 extraneous
print(sols(Eq(sqrt(5*x - 4), sqrt(3*x + 10))) == [7])         # D
# key idea / gold / mistakes
print(simplify(expand((sqrt(x) + 9)**2) - (x + 18*sqrt(x) + 81)) == 0)
print(simplify(expand((sqrt(x) + 6)**2) - (x + 12*sqrt(x) + 36)) == 0)
print(sorted(solve(Eq(x**2, 16), x)) == [-4, 4])
print(simplify(6/sqrt(2) - 3*sqrt(2)) == 0)

# Practice
print(sols(Eq(sqrt(x), 9)) == [81])                           # (a)
print(sols(Eq(sqrt(x + 7), 4)) == [9])                        # (b)
print(sols(Eq(sqrt(2*x - 1) - 3, 2)) == [13])                 # (c)
print(sols(Eq(3*sqrt(x + 2), 15)) == [23])                    # (d)
print(sols(Eq(sqrt(x) + 8, 3)) == [], (sqrt(x) + 8).subs(x, 25) == 13)  # (e)
print(sols(Eq(sqrt(4*x + 1), sqrt(x + 10))) == [3])           # (f)
print(sols(Eq(5 - sqrt(3*x), -1)) == [12])                    # (g)
print(solve(Eq(60, sqrt(24*d)), d) == [150])                  # (h)
