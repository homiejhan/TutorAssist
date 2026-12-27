# GE.11.7 verification: sympy — expand standard forms, compare with general forms, and recover
# center/radius from general forms by solving for the point equidistant (gradient = 0 at center).
from sympy import symbols, expand, sqrt, Rational, simplify, solve, diff, Eq
x, y = symbols('x y', real=True)
def center_radius(general):
    """center = critical point of the general-form polynomial; r^2 = -value there (coefficient of x^2 is 1)."""
    s = solve([diff(general, x), diff(general, y)], [x, y], dict=True)[0]
    return (s[x], s[y]), -general.subs(s)
# derivation figure: C(1,2), P(5,5), r = 5
print((5 - 1)**2 + (5 - 2)**2 == 25)
# expansion example in the Key idea
print(expand((x - 2)**2 + (y + 4)**2 - 9) == x**2 + y**2 - 4*x + 8*y + 11)
# Example A
eqA = (x + 3)**2 + (y - 4)**2 - 36; print(eqA.subs({x: 3, y: 4}) == 0, center_radius(expand(eqA)) == ((-3, 4), 36))
# Example B
r2 = (5 - 2)**2 + (3 + 1)**2; eqB = (x - 2)**2 + (y + 1)**2 - 25
print(r2 == 25, eqB.subs({x: 5, y: 3}) == 0, eqB.subs({x: -1, y: -5}) == 0)
# Example C
c, rr = center_radius(expand((x - 5)**2 + (y + 2)**2 - 18)); print(c == (5, -2), simplify(sqrt(rr) - 3*sqrt(2)) == 0)
# Example D
gD = x**2 + y**2 - 6*x + 10*y + 9; c, rr = center_radius(gD); print(c == (3, -5), rr == 25, gD.subs({x: 3, y: 0}) == 0)
# Practice
print(expand(x**2 + y**2 - 49).subs({x: 7, y: 0}) == 0)                                     # (a)
print(center_radius(expand((x - 4)**2 + (y + 2)**2 - Rational(25, 4))) == ((4, -2), Rational(25, 4)))  # (b)
print((5 + 1)**2 + (11 - 3)**2 == 100)                                                       # (c)
c, rr = center_radius(expand((x + 6)**2 + y**2 - 20)); print(c == (-6, 0), simplify(sqrt(rr) - 2*sqrt(5)) == 0)  # (d)
print(center_radius(x**2 + y**2 + 4*x - 2*y - 20) == ((-2, 1), 25))                          # (e)
print(center_radius(x**2 + y**2 - 10*x + 16) == ((5, 0), 9))                                 # (f)
cx, cy = Rational(-3 + 5, 2), Rational(2 + 8, 2); g = (x - cx)**2 + (y - cy)**2 - 25
print((cx, cy) == (1, 5), g.subs({x: -3, y: 2}) == 0, g.subs({x: 5, y: 8}) == 0)            # (g)
f = lambda X, Y: (X - 3)**2 + (Y + 2)**2
print(f(6, 1) == 18 and f(6, 1) > 16, f(5, 1) == 13 and f(5, 1) < 16)                        # (h)
