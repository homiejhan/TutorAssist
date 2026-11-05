"""Independent check for lesson A2.3.6 — sympy builds each equation from its roots and re-solves."""
from sympy import I, sqrt, simplify, expand, solve, symbols, Rational, Poly, discriminant
x, b = symbols('x b')
def eq(a, c): return simplify(expand(a - c)) == 0
def from_roots(r1, r2, mult=1): return expand(mult*(x - r1)*(x - r2))
def rootset(expr): return set(solve(expr, x))
def same(a, c): return len(a) == len(c) and all(any(eq(u, v) for v in c) for u in a)
# A
print("A", eq(from_roots(Rational(5,2), -4, 2), 2*x**2 + 3*x - 20), eq((2*x-5)*(x+4), 2*x**2+3*x-20))
# B
print("B", eq(from_roots(3+sqrt(7), 3-sqrt(7)), x**2 - 6*x + 2), same(rootset(x**2 - 6*x + 2), {3+sqrt(7), 3-sqrt(7)}))
# C
print("C", eq(from_roots(1-4*I, 1+4*I), x**2 - 2*x + 17), eq((x**2 - 2*x + 17).subs(x, 1-4*I), 0))
# D(i)
r1, r2 = Rational(-3,2), Rational(1,3); P = Poly(6*x**2 + 7*x - 3, x); a_, b_, c_ = P.all_coeffs()
print("D(i)", eq(r1 + r2, -b_/a_), eq(r1*r2, c_/a_), same(rootset(6*x**2 + 7*x - 3), {r1, r2}))
# D(ii)
kk = expand((3+2*I)*(3-2*I)); print("D(ii) k=13", kk == 13, same(rootset(x**2 - 6*x + 13), {3+2*I, 3-2*I}), discriminant(Poly(x**2-6*x+13, x)) == -16)
# gold / mistakes
print("gold", eq(from_roots(4, -7), x**2 + 3*x - 28), "mistake", eq(from_roots(2, 5), x**2 - 7*x + 10))
# practice
print("(a)", eq(from_roots(3, -8), x**2 + 5*x - 24), same(solve(x**2 + 5*x - 24, x), [3, -8]))
print("(b)", eq(from_roots(Rational(-2,3), 5, 3), 3*x**2 - 13*x - 10), eq((3*x+2)*(x-5), 3*x**2-13*x-10))
print("(c)", eq(from_roots(2+sqrt(5), 2-sqrt(5)), x**2 - 4*x - 1), same(rootset(x**2-4*x-1), {2+sqrt(5), 2-sqrt(5)}))
print("(d)", eq(from_roots(6*I, -6*I), x**2 + 36))
print("(e)", eq(from_roots(-1+3*I, -1-3*I), x**2 + 2*x + 10), same(rootset(x**2+2*x+10), {-1+3*I, -1-3*I}))
print("(f)", eq(from_roots(4-I, 4+I), x**2 - 8*x + 17), eq((x**2-8*x+17).subs(x, 4-I), 0))
P = Poly(4*x**2 - 8*x - 5, x); a_, b_, c_ = P.all_coeffs(); r1, r2 = Rational(5,2), Rational(-1,2)
print("(g)", eq(r1+r2, -b_/a_), eq(r1*r2, c_/a_), same(rootset(4*x**2-8*x-5), {r1, r2}))
bb = solve(expand((x-(4+3*I))*(x-(4-3*I))) - (x**2 + b*x + 25), b)
print("(h) b=-8", bb == [-8], same(rootset(x**2 - 8*x + 25), {4+3*I, 4-3*I}))
