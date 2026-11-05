from sympy import *
x, t = symbols('x t', real=True)
def area(f, g, a, b):
    # area = integral of |f-g|, computed by splitting at crossings
    zs = sorted(set([z for z in solve(Eq(f, g), x) if z.is_real and a < z < b]))
    pts = [a] + zs + [b]
    return sum(abs(integrate(f - g, (x, pts[i], pts[i+1]))) for i in range(len(pts)-1))
import scipy.integrate as si
def num(f, g, a, b):
    h = lambdify(x, Abs(f - g), 'math'); return si.quad(h, float(a), float(b), limit=200)[0]
# Example A
print(sorted(solve(Eq(x + 4, x**2 - 2*x), x)) == [-1, 4], area(x + 4, x**2 - 2*x, -1, 4) == Rational(125, 6))
print(Rational(125, 6) < 45 and min([(x**2 - 2*x).subs(x, 1)]) == -1)
# Example B
f, g = x**3 - 2*x**2, 3*x
print(sorted(solve(Eq(f, g), x)) == [-1, 0, 3], integrate(f - g, (x, -1, 0)) == Rational(7, 12),
      integrate(g - f, (x, 0, 3)) == Rational(45, 4), area(f, g, -1, 3) == Rational(71, 6),
      integrate(f - g, (x, -1, 3)) == Rational(-32, 3), f.subs(x, -Rational(1, 2)) == -Rational(5, 8))
# Example C
print(integrate(x**2, (x, 0, 2)) + integrate(6 - x, (x, 2, 6)) == Rational(32, 3))
# Practice
print(area(x**2 + 2, -x, 0, 2) == Rational(26, 3))                     # a
print(area(x**2, 2*x + 3, -1, 3) == Rational(32, 3))                   # b
print(area(x**2 - 4, 4 - x**2, -2, 2) == Rational(64, 3))              # c
print(area(sqrt(x), x/2, 0, 4) == Rational(4, 3))                       # d
print(abs(num(sin(x), cos(x), 0, pi) - 2*sqrt(2).evalf()) < 1e-9)       # e
print(sorted(solve(Eq(x**3, x**2 + 2*x), x)) == [-1, 0, 2], area(x**3, x**2 + 2*x, -1, 2) == Rational(37, 12))  # f
print(integrate(sqrt(x), (x, 0, 1)) + integrate(2 - x, (x, 1, 2)) == Rational(7, 6), solve(Eq(sqrt(x), 2 - x), x) == [1])  # g
print(area(4*sqrt(x), x, 0, 16) == Rational(128, 3), integrate(4*sqrt(x), (x, 0, 16)) == Rational(512, 3))  # h
