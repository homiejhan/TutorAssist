"""Verification for A1.5.5 — Direct Variation. One True/False per item."""
from fractions import Fraction as F
import sympy as sp

x, y, k = sp.symbols('x y k')


def direct_k(eq):
    """Solve eq for y; return k if y == k*x exactly, else None."""
    sol = sp.solve(eq, y)
    if len(sol) != 1:
        return None
    e = sp.expand(sol[0])
    p = sp.Poly(e, x)
    if p.degree() == 1 and p.coeff_monomial(1) == 0:
        return p.coeff_monomial(x)
    return None


def ratios(pairs):
    return [F(b) / F(a) for a, b in pairs if a != 0]


# Example A
print(direct_k(sp.Eq(y, -7 * x)) == -7)
print(direct_k(sp.Eq(4 * x - 6 * y, 0)) == sp.Rational(2, 3) and 4 * 3 - 6 * 2 == 0)
print(direct_k(sp.Eq(3 * x + y, 9)) is None and sp.Eq(3 * x + y, 9).subs({x: 0, y: 9}) == True)
# Example B
t1 = [(2, F(9)), (5, F(45, 2)), (8, F(36))]
print(len(set(ratios(t1))) == 1 and ratios(t1)[0] == F(9, 2))
t2 = [(1, 3), (2, 5), (4, 9)]
print(ratios(t2) == [F(3), F(5, 2), F(9, 4)] and all(2 * a + 1 == b for a, b in t2))
# Example C
kk = F(21, 6)
print(kk == F(7, 2) and kk * 10 == 35 and 6 * 35 == 21 * 10)
# Example D
print([12 * t for t in range(4)] == [0, 12, 24, 36] and F(12 - 0, 1 - 0) == 12)
# Common mistakes
print(direct_k(sp.Eq(3 * x, -4 * y)) == sp.Rational(-3, 4) and F(10, 4) == F(5, 2))

# Practice
print(direct_k(sp.Eq(y, sp.Rational(5, 2) * x)) == sp.Rational(5, 2))                       # (a i)
print(direct_k(sp.Eq(5 * y, 2 * x)) == sp.Rational(2, 5))                                    # (a ii)
print(direct_k(sp.Eq(y, x + 4)) is None)                                                     # (a iii)
print(direct_k(sp.Eq(6 * x + 2 * y, 0)) == -3)                                               # (a iv)
tb = [(3, -12), (6, -24), (9, -36)]
print(len(set(ratios(tb))) == 1 and ratios(tb)[0] == -4)                                      # (b)
tc = [(2, 7), (4, 11), (6, 15)]
print(ratios(tc) == [F(7, 2), F(11, 4), F(5, 2)] and all(2 * a + 3 == b for a, b in tc))      # (c)
print(F(18, 4) == F(9, 2) and F(9, 2) * 14 == 63 and 18 * 14 == 4 * 63)                      # (d)
print(F(-2, 5) * (-20) == 8 and sp.solve(sp.Eq(8, sp.Rational(-2, 5) * x), x) == [-20])      # (e)
print(F(15, 6) == F(5, 2))                                                                   # (f)
print([9 * t for t in range(4)] == [0, 9, 18, 27] and 9 * 2 == 2 * 9 * 1)                     # (g)
print(F(49, 2) / 7 == F(7, 2) and F(7, 2) * 20 == 70 and F(49, 2) * 20 == 7 * 70)             # (h)
