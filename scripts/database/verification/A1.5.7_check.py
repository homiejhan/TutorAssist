"""Verification for A1.5.7 — Point-Slope Form. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y = sp.symbols('x y')
R = sp.Rational


def same_line(e1, e2):
    p1 = sp.Poly(sp.expand(e1.lhs - e1.rhs), x, y)
    p2 = sp.Poly(sp.expand(e2.lhs - e2.rhs), x, y)
    if p1.monoms() != p2.monoms():
        return False
    return len({sp.nsimplify(a / b) for a, b in zip(p1.coeffs(), p2.coeffs())}) == 1


def ps(m, pt):
    return sp.Eq(y - pt[1], m * (x - pt[0]))


def slope(p, q):
    return F(q[1] - p[1]) / F(q[0] - p[0])


def through(eq, pt):
    return bool(sp.simplify((eq.lhs - eq.rhs).subs({x: pt[0], y: pt[1]})) == 0)


# Example A
print(same_line(ps(R(3, 4), (-4, 1)), sp.Eq(y - 1, R(3, 4) * (x + 4))) and through(ps(R(3, 4), (-4, 1)), (-4, 1)))
print(same_line(ps(-2, (5, 0)), sp.Eq(y, -2 * (x - 5))))
print(same_line(ps(0, (1, -6)), sp.Eq(y, -6)))
# Example B
eB = sp.Eq(y + 1, R(-2, 3) * (x - 2))
print(all(through(eB, p) for p in [(2, -1), (5, -3), (-1, 1)]) and slope((-1, 1), (5, -3)) == F(-2, 3))
print(same_line(eB, sp.Eq(y, R(-2, 3) * x + R(1, 3))))  # the graphed line
# Example C
pC = [(-2, 7), (4, -2)]
print(slope(*pC) == F(-3, 2))
print(same_line(ps(R(-3, 2), pC[0]), sp.Eq(y, R(-3, 2) * x + 4)) and same_line(ps(R(-3, 2), pC[1]), sp.Eq(y, R(-3, 2) * x + 4)))
print(same_line(sp.Eq(y, R(-3, 2) * x + 4), sp.Eq(3 * x + 2 * y, 8)) and all(3 * a + 2 * b == 8 for a, b in pC))
# Example D
print(slope((2, 170), (5, 335)) == 55 and same_line(ps(55, (2, 170)), sp.Eq(y, 55 * x + 60)))
print(55 * 8 + 60 == 500 and 55 * 5 + 60 == 335)
# Common mistakes
print(through(sp.Eq(y + 4, 3 * (x + 1)), (-1, -4)) and sp.expand(R(-3, 2) * (x + 2)) == R(-3, 2) * x - 3)

# Practice
print(same_line(ps(R(2, 3), (6, -1)), sp.Eq(y + 1, R(2, 3) * (x - 6))))              # (a i)
print(same_line(ps(-5, (-2, 4)), sp.Eq(y - 4, -5 * (x + 2))))                        # (a ii)
eb = sp.Eq(y - 2, R(1, 2) * (x + 4))
print(through(eb, (-4, 2)) and through(eb, (-2, 3)) and same_line(eb, sp.Eq(y, R(1, 2) * x + 4)))  # (b)
ec = sp.Eq(y + 3, -3 * (x - 1))
print(through(ec, (1, -3)) and through(ec, (2, -6)) and same_line(ec, sp.Eq(y, -3 * x)))  # (c)
print(same_line(ps(R(-3, 4), (8, -1)), sp.Eq(y, R(-3, 4) * x + 5)))                  # (d)
pe = [(-3, -5), (1, 7)]
print(slope(*pe) == 3 and same_line(ps(3, pe[1]), sp.Eq(y, 3 * x + 4)) and through(sp.Eq(y, 3 * x + 4), pe[0]))  # (e)
ef = ps(R(-4, 5), (2, 3))
print(same_line(ef, sp.Eq(4 * x + 5 * y, 23)) and 4 * 2 + 5 * 3 == 23)             # (f)
pg = [(3, 1), (-3, -7)]
eg = ps(R(4, 3), pg[0])
print(slope(*pg) == F(4, 3) and same_line(eg, sp.Eq(y, R(4, 3) * x - 3)))             # (g)
print(sp.solve(eg.subs(x, 0), y) == [-3] and sp.solve(eg.subs(y, 0), x) == [R(9, 4)] and through(eg, pg[1]))
ph = [(4, 11), (10, 23)]
print(slope(*ph) == 2 and same_line(ps(2, ph[0]), sp.Eq(y, 2 * x + 3)) and 2 * 15 + 3 == 33 and 2 * 10 + 3 == 23)  # (h)
