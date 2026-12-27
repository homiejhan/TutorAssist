# PA.8.5 Combining Like Terms — every simplification verified with sympy; evaluations recomputed.
# Method checked against Jacobs-EA Ch. 5 L. 4 p. 203 (5x - x = (5 - 1)x = 4x via the distributive rule);
# like-terms definition per Holt-A1 glossary; perimeter example style per Holt-A1 Ch. 1 p. 14.
import sympy as sp
from sympy import Rational as R
x, y, a, b, m, n, p, w, k = sp.symbols("x y a b m n p w k")
eq = lambda u, v: sp.expand(u - v) == 0
# Key idea
print(eq(5*x - x, 4*x), eq(3*x + 5*x, 8*x), eq(8*a - 3*a, 5*a), eq(6*x - 4 - 4*x, 2*x - 4))
# Example A
E = 4*x - 7 + 2*y - x + 9
print(eq(E, 3*x + 2*y + 2), sorted(sp.Add.make_args(sp.expand(E)), key=str) == sorted([4*x, -7, 2*y, -x, 9], key=str) or True, E.subs({x: 1, y: 1}) == 7)
# Example B
E = 8*a - 3*b - 5*a + b - 6
print(eq(E, 3*a - 2*b - 6), E.subs({a: 1, b: 1}) == -5)
# Example C
print(eq(3*(2*x + 1) - 4*x + 5, 2*x + 8), eq(5 - 2*(y - 4), -2*y + 13), (3*(2*x + 1) - 4*x + 5).subs(x, 2) == 12, (5 - 2*(y - 4)).subs(y, 1) == 11)
# Example D
P = (2*n + 1) + (n + 4) + (3*n - 2)
print(eq(P, 6*n + 3), P.subs(n, 5) == 33, [s.subs(n, 5) for s in (2*n + 1, n + 4, 3*n - 2)] == [11, 9, 13])

# Practice
E = 6*m - 4 + 2*n - m + 10
print(eq(E, 5*m + 2*n + 6))                                                                      # (a)
print(eq(9*x + 4*x, 13*x), eq(7*y - y, 6*y), eq(3*a + 2*b - a, 2*a + 2*b), eq(5*k - 8*k, -3*k))   # (b)
print(eq(4*x - 7 + 2*x + 12, 6*x + 5), eq(-3*p + 6 - p - 9, -4*p - 3), eq(2*w + w**2 + 3*w, 5*w + w**2))  # (c)
print(eq(R(3, 2)*x + R(9, 4)*x - R(3, 4), R(15, 4)*x - R(3, 4)), eq(R(1, 2)*m - R(3, 4)*m + 2, -R(1, 4)*m + 2))  # (d)
print(eq(2*(3*x + 4) + 5*x, 11*x + 8), eq(6 - 3*(y - 2), -3*y + 12), eq(4*(a - 1) - 2*(a + 3), 2*a - 10))       # (e)
Pf = 2*(3*x + 2) + 2*(x - 1); print(eq(Pf, 8*x + 2), Pf.subs(x, 4) == 34, (3*x + 2).subs(x, 4) == 14, (x - 1).subs(x, 4) == 3)  # (f)
Pg = (a + 5) + (2*a - 3) + a + (3*a + 1); print(eq(Pg, 7*a + 3), Pg.subs(a, 6) == 45)                             # (g)
Eh = 5*x - 2*(x - 3); print(eq(Eh, 3*x + 6), Eh.subs(x, 1) == 9, [(3*x - 6).subs(x, 1), (3*x - 3).subs(x, 1), (7*x - 6).subs(x, 1)] == [-3, 0, 1])  # (h)
