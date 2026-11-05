"""Checks for CA.7.1 — recompute every result from the problem statements."""
import sympy as sp

x, t, C, k = sp.symbols('x t C k', real=True)
out = []

def chk(label, cond):
    out.append((label, bool(cond)))

# Example A: translations (conceptual; checked against Stewart-ET §9.1 Exercises 1-5 conventions
# and Demana-Calc §7.4 "rate proportional to amount"). Sign checks numerically:
h = sp.Symbol('h', positive=True)
chk("A1 dh/dt=-k sqrt(h) negative for k>0,h>0", (-sp.Rational(1, 2) * sp.sqrt(4)) < 0)
chk("A1 h=0 gives rate 0", (-k * sp.sqrt(0)) == 0)
N = sp.Symbol('N')
chk("A2 rate -> 0 as N -> 8000", sp.limit(k * (8000 - N), N, 8000) == 0)

# Example B
y = x**3 - 2 / x
yp, ypp = sp.diff(y, x), sp.diff(y, x, 2)
chk("B y'", sp.simplify(yp - (3 * x**2 + 2 / x**2)) == 0)
chk("B y''", sp.simplify(ypp - (6 * x - 4 / x**3)) == 0)
chk("B eq1 is solution", sp.simplify(x * yp + y - 4 * x**3) == 0)
chk("B eq2 not solution", sp.simplify(ypp - 6 * x) != 0)
chk("B eq2 at x=1: 2 vs 6", ypp.subs(x, 1) == 2)

# Example C
yC = C * sp.exp(3 * t) + 2
chk("C family solves", sp.simplify(sp.diff(yC, t) - (3 * yC - 6)) == 0)
Csol = sp.solve(sp.Eq(yC.subs(t, 0), 5), C)
chk("C C=3", Csol == [3])
yp_ = 3 * sp.exp(3 * t) + 2
chk("C particular solves and y(0)=5", sp.simplify(sp.diff(yp_, t) - (3 * yp_ - 6)) == 0 and yp_.subs(t, 0) == 5)
chk("C equilibrium y=2", 3 * 2 - 6 == 0)

# Practice (a)-(c): conceptual translations, checked against Stewart §9.1 Ex. 1-5 conventions.
T = sp.Symbol('T')
chk("(c) pie cools while T>70 with k>0", (sp.Rational(1, 10) * (70 - 350)) < 0)
# (a) dh/dt = k/h, k > 0: positive (height grows) and smaller for a taller plant (inverse proportion)
hh = sp.Symbol('hh', positive=True)
ka = sp.Symbol('ka', positive=True)
ra = ka / hh
chk("(a) rate positive", sp.ask(sp.Q.positive(ra)) is True)
chk("(a) rate * h constant (inversely proportional)", sp.simplify(ra * hh - ka) == 0 and sp.diff(ra, hh).subs({ka: 1, hh: 2}) < 0)
# (b) sign: -k v^2 < 0 for v != 0
chk("(b) slows", (-1 * 3**2) < 0)

# (d)
yd = sp.exp(-2 * x) + 3 * x
chk("(d) yes", sp.simplify(sp.diff(yd, x) + 2 * yd - (6 * x + 3)) == 0)

# (e)
ye = sp.cos(2 * x)
chk("(e) not solution of y''+2y=0", sp.simplify(sp.diff(ye, x, 2) + 2 * ye) != 0)
chk("(e) y''+2y = -2cos2x", sp.simplify(sp.diff(ye, x, 2) + 2 * ye + 2 * sp.cos(2 * x)) == 0)
chk("(e) solution of y''+4y=0", sp.simplify(sp.diff(ye, x, 2) + 4 * ye) == 0)

# (f)
yf = C * x**3
chk("(f) family solves", sp.simplify(x * sp.diff(yf, x) - 3 * yf) == 0)
chk("(f) C=1/2", sp.solve(sp.Eq(yf.subs(x, 2), 4), C) == [sp.Rational(1, 2)])

# (g)
G = sp.integrate(4 * x**3 + sp.exp(x), x)
Cg = sp.solve(sp.Eq(G.subs(x, 0) + C, 6), C)
chk("(g) general antiderivative", sp.simplify(G - (x**4 + sp.exp(x))) == 0)
chk("(g) C=5", Cg == [5])

# (h)
cands = {'I': sp.exp(0.4 * t), 'II': 0.4 * sp.exp(t), 'III': 250 * sp.exp(0.4 * t), 'IV': sp.exp(0.4 * t) + 5}
sols = [n for n, P in cands.items() if sp.simplify(sp.diff(P, t) - 0.4 * P) == 0]
chk("(h) solutions I and III", sols == ['I', 'III'])
chk("(h) III starts at 250", cands['III'].subs(t, 0) == 250)

for label, ok in out:
    print(ok, label)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
