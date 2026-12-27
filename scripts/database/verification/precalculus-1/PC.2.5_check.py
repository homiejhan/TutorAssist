"""PC.2.5 checks: every equivalent form recomputed with sympy (expand / factor / div / binomial)."""
import sympy as sp

x = sp.symbols('x')

def eq(a, b):
    return sp.simplify(a - b) == 0

def qr(n, d):
    q, r = sp.div(sp.Poly(n, x), sp.Poly(d, x))
    return q.as_expr(), r.as_expr()

out = []
# Example A
P = 2*(x + 1)**2*(x - 3)
out.append(("A standard 2x^3 - 2x^2 - 10x - 6", sp.expand(P) == 2*x**3 - 2*x**2 - 10*x - 6))
out.append(("A intermediate x^3 - x^2 - 5x - 3", sp.expand((x + 1)**2*(x - 3)) == x**3 - x**2 - 5*x - 3))
out.append(("A zeros -1 (double), 3; y-int -6", sp.roots(sp.expand(P), x) == {-1: 2, 3: 1} and P.subs(x, 0) == -6))
out.append(("A end behavior: -oo at -oo, +oo at +oo", sp.limit(P, x, -sp.oo) == -sp.oo and sp.limit(P, x, sp.oo) == sp.oo))
# Example B
r = (2*x**2 + x - 6)/(x**2 - x - 2)
out.append(("B factored (2x-3)(x+2)/((x-2)(x+1))", sp.factor(2*x**2 + x - 6) == (x + 2)*(2*x - 3) and sp.factor(x**2 - x - 2) == (x - 2)*(x + 1)))
q, rem = qr(2*x**2 + x - 6, x**2 - x - 2)
out.append(("B quotient 2, remainder 3x - 2", q == 2 and rem == 3*x - 2))
out.append(("B HA y = 2; crosses at x = 2/3", sp.limit(r, x, sp.oo) == 2 and sp.solve(sp.Eq(r, 2), x) == [sp.Rational(2, 3)]))
out.append(("B y-int r(0) = 3", r.subs(x, 0) == 3))
# Example C
rc = (3*x - 1)/(x - 2)
out.append(("C 3 + 5/(x-2)", eq(rc, 3 + 5/(x - 2))))
out.append(("C check r(3) = 8 = 3 + 5", rc.subs(x, 3) == 8))
# Example D
PD = (x - 2)**4 - 16
out.append(("D standard x^4 - 8x^3 + 24x^2 - 32x", sp.expand(PD) == x**4 - 8*x**3 + 24*x**2 - 32*x))
out.append(("D binomial coefficients 1,4,6,4,1", [sp.binomial(4, k) for k in range(5)] == [1, 4, 6, 4, 1]))
out.append(("D factored x(x-4)(x^2-4x+8)", sp.expand(x*(x - 4)*(x**2 - 4*x + 8)) == sp.expand(PD)))
out.append(("D x^2-4x+8 has no real zeros (disc -16)", sp.discriminant(x**2 - 4*x + 8, x) == -16))
out.append(("D minimum -16 at x = 2", PD.subs(x, 2) == -16 and all(PD.subs(x, t) >= -16 for t in range(-5, 10))))
out.append(("D check P(1) = -15 in all forms", PD.subs(x, 1) == -15 and (1 - 8 + 24 - 32) == -15 and (1*(1 - 4)*(1 - 4 + 8)) == -15))

# Practice
Pa = -(x - 1)*(x + 2)**2
out.append(("(a) standard -x^3 - 3x^2 + 4; y-int 4", sp.expand(Pa) == -x**3 - 3*x**2 + 4 and Pa.subs(x, 0) == 4))
out.append(("(a) ends: +oo at -oo, -oo at +oo", sp.limit(Pa, x, -sp.oo) == sp.oo and sp.limit(Pa, x, sp.oo) == -sp.oo))
out.append(("(b) x^3 - 2x^2 - 9x + 18 = (x-2)(x-3)(x+3)", sp.expand((x - 2)*(x - 3)*(x + 3)) == x**3 - 2*x**2 - 9*x + 18))
out.append(("(c) (4x+7)/(x+1) = 4 + 3/(x+1)", eq((4*x + 7)/(x + 1), 4 + 3/(x + 1))))
rd = (x**2 + 3*x - 4)/(x**2 - 16)
out.append(("(d) hole (-4, 5/8), VA 4, zero 1", sp.limit(rd, x, -4) == sp.Rational(5, 8) and sp.limit(rd, x, 4, '+') == sp.oo
            and sp.solve(sp.cancel(rd), x) == [1]))
q, rem = qr(x**3 - 2*x**2 + 5, x - 1)
out.append(("(e) quotient x^2 - x - 1, remainder 4", q == x**2 - x - 1 and rem == 4))
q, rem = qr(2*x**2 - 3*x + 5, x**2 + 1)
rf = (2*x**2 - 3*x + 5)/(x**2 + 1)
out.append(("(f) 2 + (3 - 3x)/(x^2+1); crosses y=2 at x=1", q == 2 and rem == -3*x + 3 and sp.solve(sp.Eq(rf, 2), x) == [1] and rf.subs(x, 1) == 2))
poly = sp.Poly(sp.expand((2*x - 1)**5), x)
out.append(("(g) coefficient of x^3 in (2x-1)^5 is 80; y-int -1", poly.coeff_monomial(x**3) == 80 and poly.coeff_monomial(1) == -1))
out.append(("(g) by the theorem: C(5,2)*2^3*(-1)^2 = 80", sp.binomial(5, 2)*2**3*(-1)**2 == 80))
out.append(("(g) leading term 32x^5", poly.coeff_monomial(x**5) == 32))
rh = (x**2 - 4)/(x - 1)
q, rem = qr(x**2 - 4, x - 1)
out.append(("(h) quotient x + 1, remainder -3", q == x + 1 and rem == -3))
out.append(("(h) zeros +-2, y-int 4", sorted(sp.solve(x**2 - 4, x)) == [-2, 2] and rh.subs(x, 0) == 4))

for name, ok in out:
    print(ok, name)
