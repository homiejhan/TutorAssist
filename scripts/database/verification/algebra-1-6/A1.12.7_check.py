"""A1.12.7 Nonlinear Systems — every system solved from its equations with sympy."""
from sympy import expand, symbols, Rational, solve, Eq, discriminant, Poly

x, y, t = symbols('x y t', real=True)

def sys(e1, e2):
    return sorted([(s[x], s[y]) for s in solve([e1, e2], [x, y], dict=True)])

# Example A
print(sys(Eq(y, x**2 - 4*x + 3), Eq(y, x - 1)) == [(1, 0), (4, 3)])
# Example B
print(sys(Eq(y, x**2 - 2*x + 5), Eq(y, 2*x + 1)) == [(2, 5)])
# Example C
print(sys(Eq(3*x - y, 1), Eq(y, x**2 - 5)) == [(-1, -4), (4, 11)])
print(sys(Eq(x - y, 2), Eq(y, x**2 + 3)) == [], discriminant(Poly(x**2 - x + 5, x)) == -19, (x**2 + 3).subs(x, 0) == 3 and all((x**2 + 3).subs(x, v) >= 3 for v in range(-5, 6)))
# Example D
print(sorted(solve(Eq(-16*t**2 + 60*t, 12*t), t)) == [0, 3], 12*3 == 36, (-16*t**2 + 60*t).subs(t, 3) == 36)

# Practice
print(sys(Eq(y, x**2 - 2), Eq(y, x)) == [(-1, -1), (2, 2)])                      # (a)
print(sys(Eq(y, x**2 + 4*x + 1), Eq(y, x + 5)) == [(-4, 1), (1, 6)])            # (b)
print(sys(Eq(y, 2*x**2 - 3*x + 2), Eq(y, x)) == [(1, 1)])                        # (c)
print(sys(Eq(y, x**2 - 3), Eq(2*x - y, 0)) == [(-1, -2), (3, 6)])                # (d)
print(sys(Eq(y, x**2 + 1), Eq(x - y, 1)) == [], discriminant(Poly(x**2 - x + 2, x)) == -7)  # (e)
# (f) substituting gives a quadratic (degree 2: at most 2 roots), then the two points
print(Poly(x**2 + 2 - (2*x + 5), x).degree() == 2, expand(x**2 + 2 - (2*x + 5)) == x**2 - 2*x - 3, sys(Eq(y, x**2 + 2), Eq(y, 2*x + 5)) == [(-1, 3), (3, 11)])
print(sorted(solve(Eq(-16*t**2 + 50*t, 10*t), t)) == [0, Rational(5, 2)], 10*Rational(5, 2) == 25, (-16*t**2 + 50*t).subs(t, Rational(5, 2)) == 25)  # (g)
