"""Independent check for lesson A2.3.5 — sympy recomputes every solution and discriminant from the statement."""
from sympy import I, sqrt, simplify, expand, solve, symbols, Rational, discriminant, Poly, factor, S
x, k = symbols('x k')
def eq(a, b): return simplify(expand(a - b)) == 0
def sols(expr): return set(solve(expr, x))
def same(a, b): return all(any(eq(u, v) for v in b) for u in a) and len(a) == len(b)
# A
print("A", same(sols(2*(x-3)**2 + 50), {3+5*I, 3-5*I}), "check", eq(2*(5*I)**2 + 50, 0))
# B
print("B", same(sols(2*x**2 + 8*x + 11), {-2 + sqrt(6)/2*I, -2 - sqrt(6)/2*I}), "check", eq(2*(x+2)**2 + 3, 2*x**2 + 8*x + 11))
# C
eC = (2*x**2 - 3*x + 5) - (x - 2)
print("C", same(sols(eC), {1 + sqrt(10)/2*I, 1 - sqrt(10)/2*I}), "check", eq(eC.subs(x, 1 + sqrt(10)/2*I), 0), "disc -40", discriminant(Poly(eC, x)) == -40)
print("C x^2", eq((1 + sqrt(10)/2*I)**2, -Rational(3,2) + sqrt(10)*I))
# D
print("D", discriminant(Poly(5*x**2 - 7*x + 3, x)) == -11, discriminant(Poly(9*x**2 + 12*x + 4, x)) == 0, discriminant(Poly(2*x**2 + 5*x - 4, x)) == 57, discriminant(Poly(6*x**2 - x - 2, x)) == 49)
print("D factors", eq(9*x**2 + 12*x + 4, (3*x+2)**2), eq(6*x**2 - x - 2, (3*x-2)*(2*x+1)))
# gold
print("gold", eq((7*x**2 + 8*x + 25) - (5*x + 6), 7*x**2 + 3*x + 19))
# mistakes
print("mistake", eq((x**2 + 5) - (4*x - 3), x**2 - 4*x + 8), eq(sqrt(-40), 2*I*sqrt(10)))
# practice
print("(a)", same(sols((x+4)**2 + 49), {-4+7*I, -4-7*I}))
print("(b)", same(sols(3*x**2 + 27), {3*I, -3*I}))
print("(c)", same(sols(x**2 - 8*x + 25), {4+3*I, 4-3*I}), "check", eq((4+3*I)**2 - 8*(4+3*I) + 25, 0))
print("(d)", same(sols(x**2 + 2*x + 6), {-1 + I*sqrt(5), -1 - I*sqrt(5)}))
print("(e)", same(sols(2*x**2 - 6*x + 7), {Rational(3,2) + sqrt(5)/2*I, Rational(3,2) - sqrt(5)/2*I}))
ef = (x**2 + 7) - (6*x - 6)
print("(f)", same(sols(ef), {3+2*I, 3-2*I}), expand(ef) == x**2 - 6*x + 13, "check", eq((3+2*I)**2 + 7, 6*(3+2*I) - 6), eq((3+2*I)**2 + 7, 12 + 12*I))
print("(g)", discriminant(Poly(4*x**2 - 12*x + 9, x)) == 0, discriminant(Poly(3*x**2 + 2*x + 4, x)) == -44, discriminant(Poly(x**2 - 3*x - 1, x)) == 13)
d = discriminant(Poly(x**2 + 6*x + k, x))
print("(h) disc 36-4k", eq(d, 36 - 4*k), "k>9", __import__("sympy").solvers.inequalities.reduce_inequalities(d < 0, k).as_set() == __import__("sympy").Interval.open(9, __import__("sympy").oo), "k=10 -> -4", d.subs(k, 10) == -4, "k=9 double", eq(x**2 + 6*x + 9, (x+3)**2))
