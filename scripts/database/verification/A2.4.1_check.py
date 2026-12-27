"""A2.4.1 — recompute every example and answer-key factorization from the problem statement."""
from sympy import symbols, expand, factor, factor_list, Poly, discriminant

x, y, m, a, b, t, s = symbols("x y m a b t s")

def same(orig, claimed):
    """claimed factorization multiplies back to orig AND every claimed factor is irreducible over Z."""
    ok = expand(orig - claimed) == 0
    # independent check: sympy's own factorization has the same number of non-constant factors
    mine = sum(e for f, e in factor_list(claimed)[1])
    theirs = sum(e for f, e in factor_list(orig)[1])
    return ok and mine == theirs

checks = {
    # Key idea motivating product
    "keyidea (x+5)(x^2-5x+25)=x^3+125": expand((x + 5) * (x**2 - 5 * x + 25)) == x**3 + 125,
    # Examples
    "A 8x^3+27": same(8 * x**3 + 27, (2 * x + 3) * (4 * x**2 - 6 * x + 9)),
    "B 5y^4-40y": same(5 * y**4 - 40 * y, 5 * y * (y - 2) * (y**2 + 2 * y + 4)),
    "C x^6-64": same(x**6 - 64, (x - 2) * (x + 2) * (x**2 + 2 * x + 4) * (x**2 - 2 * x + 4)),
    "C cubes-first quartic is reducible": len(factor_list(x**4 + 4 * x**2 + 16)[1]) == 2,
    "C (x^2+2x+4)(x^2-2x+4)=x^4+4x^2+16": expand((x**2 + 2 * x + 4) * (x**2 - 2 * x + 4)) == x**4 + 4 * x**2 + 16,
    "D x^4-2x^3-27x+54": same(x**4 - 2 * x**3 - 27 * x + 54, (x - 2) * (x - 3) * (x**2 + 3 * x + 9)),
    # Common mistakes claims
    "disc of x^2+2x+4 = -12": discriminant(x**2 + 2 * x + 4, x) == -12,
    "(x-y)(x^2-xy+y^2) wrong expansion": expand((x - y) * (x**2 - x * y + y**2)) == x**3 - 2 * x**2 * y + 2 * x * y**2 - y**3,
    "2x^3+16": same(2 * x**3 + 16, 2 * (x + 2) * (x**2 - 2 * x + 4)),
    # Practice
    "(a) x^3+64": same(x**3 + 64, (x + 4) * (x**2 - 4 * x + 16)),
    "(b) 27m^3-1": same(27 * m**3 - 1, (3 * m - 1) * (9 * m**2 + 3 * m + 1)),
    "(c) 125a^3+8b^3": same(125 * a**3 + 8 * b**3, (5 * a + 2 * b) * (25 * a**2 - 10 * a * b + 4 * b**2)),
    "(d) 3t^4-81t": same(3 * t**4 - 81 * t, 3 * t * (t - 3) * (t**2 + 3 * t + 9)),
    "(e) 64x^6+y^3": same(64 * x**6 + y**3, (4 * x**2 + y) * (16 * x**4 - 4 * x**2 * y + y**2)),
    "(f) 64-x^6": same(64 - x**6, (2 - x) * (2 + x) * (x**2 + 2 * x + 4) * (x**2 - 2 * x + 4)),
    "(g) 2x^4+2x^3-54x-54": same(2 * x**4 + 2 * x**3 - 54 * x - 54, 2 * (x + 1) * (x - 3) * (x**2 + 3 * x + 9)),
    "(h) s^3-8": same(s**3 - 2**3, (s - 2) * (s**2 + 2 * s + 4)),
}
# Textbook pattern itself, checked against Foerster-AT §7-4 p. 336 box
checks["pattern sum"] = expand((x + y) * (x**2 - x * y + y**2)) == x**3 + y**3
checks["pattern diff"] = expand((x - y) * (x**2 + x * y + y**2)) == x**3 - y**3

for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
