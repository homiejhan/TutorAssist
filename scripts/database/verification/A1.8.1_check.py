#!/usr/bin/env python3
"""A1.8.1 Polynomials — recompute every example and answer-key result from the problem statements."""
import sympy as sp

x, y, t, a, b, m, n, k, z, p = sp.symbols('x y t a b m n k z p')

def degree_mono(expr):
    """Total degree of a monomial in all its symbols (constant -> 0)."""
    poly = sp.Poly(expr, *sorted(expr.free_symbols, key=str)) if expr.free_symbols else None
    return poly.total_degree() if poly else 0

def poly_degree(expr):
    return sp.Poly(expr, *sorted(expr.free_symbols, key=str)).total_degree()

def std_form_and_lc(expr, var):
    P = sp.Poly(expr, var)
    return P.as_expr(), P.LC(), P.degree()

def nterms(expr):
    return len(sp.Add.make_args(sp.expand(expr)))

DEG_NAMES = {0: 'constant', 1: 'linear', 2: 'quadratic', 3: 'cubic', 4: 'quartic', 5: 'quintic'}
TERM_NAMES = {1: 'monomial', 2: 'binomial', 3: 'trinomial'}

def classify(expr):
    d = poly_degree(expr) if expr.free_symbols else 0
    nt = nterms(expr)
    dn = DEG_NAMES.get(d, f'{d}th-degree')
    tn = TERM_NAMES.get(nt, 'polynomial')
    return f'{dn} {tn}'

# ---- Example A
print(degree_mono(-5*a**3*b**2) == 5)
print(degree_mono(sp.Integer(7)) == 0)
print(degree_mono(2*x*y) == 2)
# ---- Example B
sf, lc, d = std_form_and_lc(7*x - 2*x**4 + 5 - x**2, x)
print(sp.expand(sf - (-2*x**4 - x**2 + 7*x + 5)) == 0 and lc == -2 and d == 4)
print(classify(7*x - 2*x**4 + 5 - x**2) == 'quartic polynomial')
# ---- Example C
print(classify(3*n - 8) == 'linear binomial')
print(classify(y**2 - 5*y + 1) == 'quadratic trinomial')
print(classify(sp.Integer(9)) == 'constant monomial')
print(classify(4*m**3) == 'cubic monomial')
print(classify(x**8 + 1) == '8th-degree binomial')
# ---- Example D
print((-16*t**2 + 48*t + 4).subs(t, 2) == 36)
print((-16*t**2 + 48*t + 4).subs(t, 0) == 4)

# ---- Practice
# (a)
print([degree_mono(e) for e in (-4*m**3*n**2, sp.Integer(12), sp.Rational(1, 2)*k, x**2*y*z)] == [5, 0, 1, 4])
# (b)
print(poly_degree(2*x**3*y - 7*x*y**4 + x) == 5)
# (c)
sf, lc, d = std_form_and_lc(3 - 8*x**2 + 5*x**4 + x, x)
print(sp.expand(sf - (5*x**4 - 8*x**2 + x + 3)) == 0 and lc == 5)
# (d)
sf, lc, d = std_form_and_lc(9*y - y**3 + 2*y**6, y)
print(sp.expand(sf - (2*y**6 - y**3 + 9*y)) == 0 and lc == 2)
# (e)
print(classify(4*k - 7) == 'linear binomial')
print(classify(t**3 + 2*t**2 - t) == 'cubic trinomial')
print(classify(sp.Integer(-6)) == 'constant monomial')
print(classify(y**6 - 4) == '6th-degree binomial')
print(classify(5*p**2 - 3*p**5) == 'quintic binomial')
# (f)
print((2*x**3 - 5*x + 1).subs(x, -2) == -5)
# (g)
print((-16*t**2 + 96*t + 5).subs(t, 3) == 149)
# (h) polynomial test: is_polynomial in x (checked against Holt-A1 §6-3 definition: whole-number exponents)
exprs = [x**3 - 2*x**-2, 5/x + 2, sp.sqrt(5)*x**3 - x, 4*x**sp.Rational(1, 2), sp.Rational(3, 4)*x**2 - 9]
print([e.is_polynomial(x) for e in exprs] == [False, False, True, False, True])
