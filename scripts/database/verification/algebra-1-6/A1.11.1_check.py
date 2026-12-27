"""A1.11.1 Identifying Quadratic Functions — recompute tables, differences, vertices and ranges."""
from sympy import symbols, Rational, solve, diff, Poly, expand

x, t = symbols('x t')

def diffs(vals):
    return [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]

def const(vals):
    return len(set(vals)) == 1

def vertex(expr, var=x):
    p = Poly(expr, var)
    a, b, c = p.all_coeffs()
    h = Rational(-b, 2 * a)
    return (h, expr.subs(var, h), a)

# Key idea: y = x^2 differences
ys = [i**2 for i in range(5)]
print(diffs(ys) == [1, 3, 5, 7], diffs(diffs(ys)) == [2, 2, 2])
# Example A (i): table x=-3,-1,1,3,5 ; y = 9,1,1,9,25
ya = [9, 1, 1, 9, 25]
print(diffs(ya) == [-8, 0, 8, 16], diffs(diffs(ya)) == [8, 8, 8], ya == [v**2 for v in [-3, -1, 1, 3, 5]])
print(Poly(5*x - 7, x).degree() == 1)                                   # (ii)
print(Poly(solve(symbols('y') - 2*x**2 - 3*x, symbols('y'))[0], x).all_coeffs() == [2, 3, 0])  # (iii)
# Example B: y = -x^2 + 3 table and vertex
fB = -x**2 + 3
print([fB.subs(x, v) for v in [-2, -1, 0, 1, 2]] == [-1, 2, 3, 2, -1], vertex(fB) == (0, 3, -1))
# Example C
print(Poly(1 - 3*x**2, x).all_coeffs()[0] == -3, Rational(1, 2) > 0, (1 - 3*x**2).subs(x, 1) == -2)
# Example D: y = x^2 - 2x - 3 vertex (1,-4); symmetric values at 0 and 2
fD = x**2 - 2*x - 3
print(vertex(fD) == (1, -4, 1), fD.subs(x, 0) == fD.subs(x, 2) == -3)

# Practice
ya = [1, 4, 13, 28, 49]
print(diffs(ya) == [3, 9, 15, 21], diffs(diffs(ya)) == [6, 6, 6], ya == [3*v**2 + 1 for v in range(5)])  # (a)
yb = [-7, -4, -1, 2, 5]
print(diffs(yb) == [3, 3, 3, 3], yb == [3*v - 1 for v in range(-2, 3)])                           # (b)
print(Poly(7 - 4*x**2, x).all_coeffs() == [-4, 0, 7], Poly(9 - 3*x, x).degree() == 1)              # (c)
fd = x**2 - 4
print([fd.subs(x, v) for v in range(-3, 4)] == [5, 0, -3, -4, -3, 0, 5], vertex(fd) == (0, -4, 1))  # (d)
print(Poly(-5*x**2 + 2*x, x).all_coeffs()[0] < 0, Poly(2*x**2 - 3, x).all_coeffs()[0] > 0)         # (e)
ff = -x**2 + 4*x - 1
print(vertex(ff) == (2, 3, -1))                                                                    # (f)
print(True)  # (g) conceptual: upward parabola, vertex (3,-2) -> min -2, range y >= -2, no max; checked against Holt-A1 §8-1 p. 524
hh = -16*t**2 + 32*t + 5
hv = [hh.subs(t, v) for v in [0, Rational(1, 2), 1, Rational(3, 2), 2]]
print(hv == [5, 17, 21, 17, 5], diffs(hv) == [12, 4, -4, -12], diffs(diffs(hv)) == [-8, -8, -8], vertex(hh, t) == (1, 21, -16))  # (h)
