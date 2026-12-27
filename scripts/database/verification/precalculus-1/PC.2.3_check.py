"""PC.2.3 checks: one-sided limits, holes, asymptotes, sign charts recomputed with sympy."""
import sympy as sp

x = sp.symbols('x')
oo = sp.oo

def side(f, a):
    return sp.limit(f, x, a, '-'), sp.limit(f, x, a, '+')

out = []
# Example A
r = (x + 1)/((x - 2)*(x + 3))
out.append(("A x->2-: -oo, 2+: +oo", side(r, 2) == (-oo, oo)))
out.append(("A x->-3-: -oo, -3+: +oo", side(r, -3) == (-oo, oo)))
out.append(("A r(1.99) < 0 < r(2.01); r(-3.01) < 0 < r(-2.99)", r.subs(x, sp.Rational(199, 100)) < 0 < r.subs(x, sp.Rational(201, 100))
            and r.subs(x, sp.Rational(-301, 100)) < 0 < r.subs(x, sp.Rational(-299, 100))))
out.append(("A r(2.01) ~ 60, r(1.99) ~ -60", abs(float(r.subs(x, 2.01)) - 60.0) < 0.5 and abs(float(r.subs(x, 1.99)) + 60.0) < 0.5))
# Example B
h = (x**2 - 4)/(x**2 - x - 2)
out.append(("B h: hole at 2, limit 4/3; VA x=-1", sp.limit(h, x, 2) == sp.Rational(4, 3) and side(h, -1)[0] in (oo, -oo)))
out.append(("B h near -1: -1-: -oo, -1+: +oo", side(h, -1) == (-oo, oo)))
g = x*(x - 3)**2/(x - 3)
out.append(("B g: hole at (3, 0)", sp.limit(g, x, 3) == 0))
n = (x - 1)/(x - 1)**2
out.append(("B n: VA at 1 with opposite sides", side(n, 1) == (-oo, oo)))
k = 2*x/(x - 1)**2
out.append(("B k = 2x/(x-1)^2: both sides +oo", side(k, 1) == (oo, oo)))
# Example C
R = (x**3 - 7*x - 6)/(x**2 - 1)
out.append(("C factorization", sp.factor(x**3 - 7*x - 6) == (x - 3)*(x + 1)*(x + 2)))
out.append(("C hole (-1, 2)", sp.limit(R, x, -1) == 2))
out.append(("C VA x=1: 1-: +oo, 1+: -oo", side(R, 1) == (oo, -oo)))
q, rem = sp.div(sp.Poly(x**2 - x - 6, x), sp.Poly(x - 1, x))
out.append(("C simplified = x - 6/(x-1): quotient x, remainder -6", q.as_expr() == x and rem.as_expr() == -6))
out.append(("C R - x -> 0 at both ends", sp.limit(R - x, x, oo) == 0 and sp.limit(R - x, x, -oo) == 0))
out.append(("C intercepts x=-2,3; y-int 6", R.subs(x, -2) == 0 and R.subs(x, 3) == 0 and R.subs(x, 0) == 6))
signs = [sp.sign(R.subs(x, t)) for t in (-3, 0, 2, 4)]
out.append(("C sign chart -,+,-,+ on (-oo,-2),(-2,1),(1,3),(3,oo)", signs == [-1, 1, -1, 1]))
out.append(("C sample R(-3) = -1.5, R(2) = -4, R(4) = 2", R.subs(x, -3) == sp.Rational(-3, 2) and R.subs(x, 2) == -4 and R.subs(x, 4) == 2))
out.append(("C note: on (-2,1) the hole at x=-1 is skipped: R(-0.5)>0", R.subs(x, sp.Rational(-1, 2)) > 0))

# Practice
out.append(("(a) 3/(x-4): 4-: -oo, 4+: +oo", side(3/(x - 4), 4) == (-oo, oo)))
fb = (x - 5)/(x**2 - 9)
out.append(("(b) at 3: (+oo, -oo); at -3: (-oo, +oo)", side(fb, 3) == (oo, -oo) and side(fb, -3) == (-oo, oo)))
out.append(("(c) (x+2)/(x-1)^2: both +oo", side((x + 2)/(x - 1)**2, 1) == (oo, oo)))
fd = (x**2 + x - 6)/(x**2 - 4)
out.append(("(d) hole (2, 5/4); at -2: (-oo, +oo)", sp.limit(fd, x, 2) == sp.Rational(5, 4) and side(fd, -2) == (-oo, oo)))
fe = (x**2 - 2*x)/(x**3 - 4*x**2 + 4*x)
out.append(("(e) factor denominators x(x-2)^2", sp.factor(x**3 - 4*x**2 + 4*x) == x*(x - 2)**2))
out.append(("(e) hole (0, -1/2); at 2: (-oo, +oo)", sp.limit(fe, x, 0) == sp.Rational(-1, 2) and side(fe, 2) == (-oo, oo)))
ff = (x + 1)/((x - 3)*(x + 1))
out.append(("(f) example: hole at -1, VA 3 with (-oo, +oo), HA 0", sp.limit(ff, x, -1) == sp.Rational(-1, 4) and side(ff, 3) == (-oo, oo)
            and sp.limit(ff, x, oo) == 0))
rg = (x**2 + 2*x - 3)/(x + 2)
q, rem = sp.div(sp.Poly(x**2 + 2*x - 3, x), sp.Poly(x + 2, x))
out.append(("(g) quotient x rem -3 -> slant y = x", q.as_expr() == x and rem.as_expr() == -3))
out.append(("(g) VA -2: (+oo, -oo)", side(rg, -2) == (oo, -oo)))
out.append(("(g) intercepts -3, 1; y-int -3/2", rg.subs(x, -3) == 0 and rg.subs(x, 1) == 0 and rg.subs(x, 0) == sp.Rational(-3, 2)))
out.append(("(g) signs -,+,-,+", [sp.sign(rg.subs(x, t)) for t in (-4, sp.Rational(-5, 2), 0, 2)] == [-1, 1, -1, 1]))
C = 80*x/(100 - x)
out.append(("(h) C(90)=720, C(99)=7920, p->100-: +oo", C.subs(x, 90) == 720 and C.subs(x, 99) == 7920 and sp.limit(C, x, 100, '-') == oo))
out.append(("(h) C(50) = 80", C.subs(x, 50) == 80))

for name, ok in out:
    print(ok, name)
print(abs(float(h.subs(x, 1.999)) - 1.3334) < 5e-5 and abs(float(h.subs(x, 2.001)) - 1.3332) < 5e-5, "B check h(1.999)~1.3334, h(2.001)~1.3332")
print(abs(float(R.subs(x, 0.99)) - 601) < 1 and float(R.subs(x, 1.01)) < -500, "C R(0.99) ~ +601, R(1.01) ~ -599")
