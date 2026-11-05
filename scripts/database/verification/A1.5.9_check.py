"""Verification for A1.5.9 — Slopes of Parallel and Perpendicular Lines. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y = sp.symbols('x y')
R = sp.Rational


def slope_of(eq):
    """Slope of a linear equation in x, y; 'v' for vertical."""
    sol = sp.solve(eq, y)
    if not sol:
        return 'v'
    return sp.Poly(sp.expand(sol[0]), x).coeff_monomial(x)


def intercept_of(eq):
    return sp.expand(sp.solve(eq, y)[0]).subs(x, 0)


def same_line(e1, e2):
    p1 = sp.Poly(sp.expand(e1.lhs - e1.rhs), x, y)
    p2 = sp.Poly(sp.expand(e2.lhs - e2.rhs), x, y)
    return p1.monoms() == p2.monoms() and len({sp.nsimplify(a / b) for a, b in zip(p1.coeffs(), p2.coeffs())}) == 1


def through(eq, pt):
    return sp.simplify((eq.lhs - eq.rhs).subs({x: pt[0], y: pt[1]})) == 0


def m(p, q):
    return F(q[1] - p[1]) / F(q[0] - p[0])


# Example A
A = [sp.Eq(y, R(3, 4) * x + 1), sp.Eq(3 * x - 4 * y, 8), sp.Eq(y, R(-4, 3) * x), sp.Eq(y + 2, R(3, 4) * (x - 4)), sp.Eq(x, 2)]
sA = [slope_of(e) for e in A]
print(sA == [R(3, 4), R(3, 4), R(-4, 3), R(3, 4), 'v'])
print(len({intercept_of(A[i]) for i in (0, 1, 3)}) == 3)  # three distinct lines
print(sp.solve(sp.Eq(R(3, 4) * x + 1, R(3, 4) * x - 2), x) == [])
# Example B
B = [sp.Eq(y, R(2, 5) * x + 1), sp.Eq(5 * x + 2 * y, 6), sp.Eq(y, -4), sp.Eq(x, 3), sp.Eq(y, R(2, 5) * x - 7)]
sB = [slope_of(e) for e in B]
print(sB == [R(2, 5), R(-5, 2), 0, 'v', R(2, 5)] and sB[0] * sB[1] == -1 and sB[4] * sB[1] == -1)
# Example C
c1 = sp.Eq(y, -2 * x + 2)
print(slope_of(c1) == -2 and through(c1, (3, -4)))
c2 = sp.Eq(y, R(-5, 3) * x - 8)
print(slope_of(c2) == R(-5, 3) and R(3, 5) * R(-5, 3) == -1 and through(c2, (-6, 2)))
# Example D
P, Q, Rr, S = (-2, 1), (3, 3), (5, -2), (0, -4)
print(m(P, Q) == F(2, 5) and m(Q, Rr) == F(-5, 2) and m(Rr, S) == F(2, 5) and m(S, P) == F(-5, 2))
print(m(P, Q) * m(Q, Rr) == -1)
# Common mistakes
print(same_line(sp.Eq(y, 3 * x + 2), sp.Eq(y - 5, 3 * (x - 1))) and slope_of(sp.Eq(5 * x + 2 * y, 6)) == R(-5, 2))
print(through(sp.Eq(y, 5 * x - 15), (4, 5)))

# Practice
a = [sp.Eq(y, -3 * x + 1), sp.Eq(y, R(1, 3) * x), sp.Eq(6 * x + 2 * y, 10), sp.Eq(y - 2, -3 * (x + 1))]
sa = [slope_of(e) for e in a]
print(sa == [-3, R(1, 3), -3, -3] and len({intercept_of(a[i]) for i in (0, 2, 3)}) == 3)   # (a)
b = [sp.Eq(y, R(2, 3) * x - 4), sp.Eq(y, R(-2, 3) * x + 4), sp.Eq(2 * x + 3 * y, 9), sp.Eq(3 * x - 2 * y, 2), sp.Eq(y, R(-3, 2) * x)]
sb = [slope_of(e) for e in b]
print(sb == [R(2, 3), R(-2, 3), R(-2, 3), R(3, 2), R(-3, 2)])                                  # (b)
print(sb[0] * sb[4] == -1 and sb[1] * sb[3] == -1 and sb[2] * sb[3] == -1 and sb[0] * sb[1] != -1)
ec = sp.Eq(y, R(1, 2) * x + 3)
print(slope_of(ec) == R(1, 2) and through(ec, (4, 5)) and not same_line(ec, sp.Eq(y, R(1, 2) * x - 3)))  # (c)
ed = sp.Eq(y, R(1, 4) * x - 4)
print(slope_of(ed) * (-4) == -1 and through(ed, (8, -2)))                                       # (d)
ee = sp.Eq(y, R(2, 5) * x + 5)
print(slope_of(sp.Eq(2 * x - 5 * y, 10)) == R(2, 5) and slope_of(ee) == R(2, 5) and through(ee, (-5, 3)))  # (e)
print(through(sp.Eq(y, 7), (1, 7)) and through(sp.Eq(x, 1), (1, 7)))                            # (f)
Aa, Bb, Cc, Dd = (0, 0), (6, 2), (5, 5), (-1, 3)
print(m(Aa, Bb) == F(1, 3) and m(Bb, Cc) == -3 and m(Cc, Dd) == F(1, 3) and m(Dd, Aa) == -3 and m(Aa, Bb) * m(Bb, Cc) == -1)  # (g)
print(slope_of(sp.Eq(3 * x + 4 * y, 12)) == R(-3, 4) and R(-3, 4) * R(4, 3) == -1 and through(sp.Eq(y, R(4, 3) * x), (0, 0)))  # (h)
