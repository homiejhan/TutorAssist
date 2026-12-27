"""A1.11.4 Transforming Quadratic Functions — widths, vertices, translations and drop times recomputed."""
from sympy import symbols, Rational, solve, expand, Poly, Abs

x, t = symbols('x t')

def vertex_of(expr):
    a, b, c = Poly(expand(expr), x).all_coeffs()
    h = Rational(-b, 2 * a)
    return (h, expand(expr).subs(x, h))

# Example A: narrowest to widest by |a|
print(sorted([(-3, 'f'), (Rational(1, 4), 'g'), (2, 'h')], key=lambda p: -abs(p[0])) == [(-3, 'f'), (2, 'h'), (Rational(1, 4), 'g')])
# Example B: g = -1/2 x^2 + 3
gB = -Rational(1, 2)*x**2 + 3
print(vertex_of(gB) == (0, 3), Abs(-Rational(1, 2)) < 1, gB.subs(x, 2) == 1)
# Example C
gC = 2*(x - 3)**2 - 1
print(vertex_of(gC) == (3, -1), gC.subs(x, 4) == 1)
gC2 = -(x + 2)**2 + 5
print(vertex_of(gC2) == (-2, 5), gC2.subs(x, -1) == 4)
# Example D
h1, h2 = -16*t**2 + 36, -16*t**2 + 100
print([s for s in solve(h1, t) if s > 0] == [Rational(3, 2)], [s for s in solve(h2, t) if s > 0] == [Rational(5, 2)], 100 - 36 == 64)
# gold box
print(vertex_of((x - 3)**2) == (3, 0), vertex_of((x + 3)**2) == (-3, 0))

# Practice
print(sorted([(Rational(1, 2), 'f'), (-5, 'g'), (1, 'h')], key=lambda p: -abs(p[0])) == [(-5, 'g'), (1, 'h'), (Rational(1, 2), 'f')])  # (a)
gb = 3*x**2 + 4
print(vertex_of(gb) == (0, 4), gb.subs(x, 1) == 7)                                   # (b)(i)
gc = -Rational(1, 3)*x**2 - 2
print(vertex_of(gc) == (0, -2), gc.subs(x, 3) == -5)                                 # (b)(ii)
gd = (x + 4)**2 - 6
print(vertex_of(gd) == (-4, -6))                                                      # (c)
ge = -2*(x - 1)**2 + 5
print(vertex_of(ge) == (1, 5), ge.subs(x, 2) == 3)                                   # (d)
# (e) conceptual: (i) sometimes (x^2-4 two zeros, x^2 none, x^2+0 one); (ii) always (vertex (h,k)); (iii) never (|2|>1 narrower) — checked against Holt-A1 §8-4 p. 545, 547 and Foerster §5-2 vertex form
print(len(solve(x**2 - 4, x)) == 2, len(solve(x**2 + 1, x, domain='RR')) == 0 or all(not s.is_real for s in solve(x**2 + 1, x)), len(solve(x**2, x)) == 1)
h1, h2 = -16*t**2 + 49, -16*t**2 + 196
print([s for s in solve(h1, t) if s > 0] == [Rational(7, 4)], [s for s in solve(h2, t) if s > 0] == [Rational(7, 2)], 196 - 49 == 147)  # (f)
