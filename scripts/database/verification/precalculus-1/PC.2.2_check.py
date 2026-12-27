"""PC.2.2 checks: limits at infinity, leading terms and slant asymptotes recomputed with sympy."""
import sympy as sp

x = sp.symbols('x')
oo = sp.oo

def L(f):
    return sp.limit(f, x, oo), sp.limit(f, x, -oo)

def quorem(n, d):
    return sp.div(sp.Poly(n, x), sp.Poly(d, x))

out = []
# Example A
f = -2*x**5 + 7*x**3 - x + 4
out.append(("A lim +oo = -oo, lim -oo = +oo", L(f) == (-oo, oo)))
g = (3 - x)*(2*x + 1)**3
out.append(("A g leading term -8x^4", sp.Poly(sp.expand(g), x).LT() == (x**4, -8) or sp.LT(sp.expand(g)) == -8*x**4))
out.append(("A g both ends -oo", L(g) == (-oo, -oo)))
# Example B
r1 = (4*x**2 - 1)/(2*x**2 + x)
r2 = (3*x + 5)/(x**2 - 4)
out.append(("B r1 -> 2 both ways", L(r1) == (2, 2)))
out.append(("B r2 -> 0 both ways", L(r2) == (0, 0)))
out.append(("B r1(100) = 39999/20100 ~ 1.990", r1.subs(x, 100) == sp.Rational(39999, 20100) and abs(float(r1.subs(x, 100)) - 1.990) < 5e-4))
out.append(("B r2(100) ~ 0.0305 > 0; r2(-100) ~ -0.0295 < 0", abs(float(r2.subs(x, 100)) - 0.0305) < 5e-5 and abs(float(r2.subs(x, -100)) + 0.0295) < 5e-5))
# Example C
n, d = 2*x**2 + 3*x - 1, x - 1
q, rem = quorem(n, d)
out.append(("C quotient 2x+5 remainder 4", q.as_expr() == 2*x + 5 and rem.as_expr() == 4))
r = n/d
out.append(("C lim +oo = oo, -oo = -oo", L(r) == (oo, -oo)))
out.append(("C r - (2x+5) -> 0", L(r - (2*x + 5)) == (0, 0)))
out.append(("C r(101) = 207.04, line 207", r.subs(x, 101) == sp.Rational(20704, 100) and 2*101 + 5 == 207))
out.append(("C r(-99) = -192.96? line -193", r.subs(x, -99) == sp.Rational(-19304, 100) and 2*(-99) + 5 == -193))

# Practice
fa = 5*x**2 - 2*x**3 + 7
out.append(("(a) leading -2x^3; +oo->-oo, -oo->+oo", sp.LT(sp.expand(fa)) == -2*x**3 and L(fa) == (-oo, oo)))
fb = -(x - 2)**2*(3*x + 1)**3
out.append(("(b) leading -27x^5; +oo->-oo, -oo->+oo", sp.LT(sp.expand(fb)) == -27*x**5 and L(fb) == (-oo, oo)))
out.append(("(c) -> -3 both ways", L((6*x**2 - x)/(3 - 2*x**2)) == (-3, -3)))
out.append(("(d) x->-oo gives 0", sp.limit((5*x - 2)/(x**3 + 1), x, -oo) == 0))
q, rem = quorem(x**2 - 5*x + 8, x - 2)
out.append(("(e) quotient x-3 rem 2", q.as_expr() == x - 3 and rem.as_expr() == 2))
out.append(("(e) VA x = 2 (numerator 4-10+8=2 != 0)", (x**2 - 5*x + 8).subs(x, 2) == 2))
q, rem = quorem(3*x**3 + 2*x - 4, x**2 + 1)
out.append(("(f) quotient 3x rem -x-4", q.as_expr() == 3*x and rem.as_expr() == -x - 4))
q, rem = quorem(x**3 + 1, x - 2)
out.append(("(g) quotient x^2+2x+4 rem 9; both ends oo", q.as_expr() == x**2 + 2*x + 4 and rem.as_expr() == 9
            and L((x**3 + 1)/(x - 2)) == (oo, oo)))
Cbar = (1500 + 12*x)/x
out.append(("(h) average cost -> 12; at 100: 27, at 1000: 13.5", sp.limit(Cbar, x, oo) == 12 and Cbar.subs(x, 100) == 27
            and Cbar.subs(x, 1000) == sp.Rational(27, 2)))

for name, ok in out:
    print(ok, name)
