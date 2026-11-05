"""PC.1.5 checks: even/odd classification recomputed from f(-x)."""
import sympy as sp

x = sp.symbols('x', real=True)

def kind(f):
    e = sp.simplify(f.subs(x, -x) - f) == 0
    o = sp.simplify(f.subs(x, -x) + f) == 0
    return 'both' if e and o else 'even' if e else 'odd' if o else 'neither'

out = []
# Example A
fA = 2*x**5 - 3*x**3 + x
gA = x**4 - 5*x**2 + 4
hA = x**3 - 2*x**2
out.append(("A f odd", kind(fA) == 'odd'))
out.append(("A f(2)=42, f(-2)=-42", fA.subs(x, 2) == 42 and fA.subs(x, -2) == -42))
out.append(("A g even", kind(gA) == 'even'))
out.append(("A g(3)=g(-3)=40", gA.subs(x, 3) == 40 and gA.subs(x, -3) == 40))
out.append(("A h neither", kind(hA) == 'neither'))
out.append(("A h(-x) = -x^3 - 2x^2", sp.expand(hA.subs(x, -x)) == -x**3 - 2*x**2))
out.append(("A h(1)=-1, h(-1)=-3", hA.subs(x, 1) == -1 and hA.subs(x, -1) == -3))
# Example B
pB = x**2 / (x**2 - 9)
kB = x / (x**2 + 1)
out.append(("B p even (domain x != +-3 symmetric)", kind(pB) == 'even' and set(sp.solve(x**2 - 9, x)) == {-3, 3}))
out.append(("B k odd", kind(kB) == 'odd'))
out.append(("B k(2)=2/5, k(-2)=-2/5", kB.subs(x, 2) == sp.Rational(2, 5) and kB.subs(x, -2) == sp.Rational(-2, 5)))
# q = sqrt(x+2): domain [-2, oo) not symmetric; q(3) defined, q(-3) not real
xx = sp.symbols('xx')
q = sp.sqrt(xx + 2)
out.append(("B q(3)=sqrt5 real, q(-3) not real", q.subs(xx, 3).is_real and not q.subs(xx, -3).is_real))
# Example C: piecewise on [0,4]
def half(t):
    if 0 <= t <= 1: return 2*t
    if 1 <= t <= 3: return 2
    if 3 <= t <= 4: return -2*t + 8
even_pts = {(-1, 2), (-3, 2), (-4, 0)}
odd_pts = {(-1, -2), (-3, -2), (-4, 0)}
out.append(("C even reflection points", {(-t, half(t)) for t in (1, 3, 4)} == even_pts))
out.append(("C odd rotation points", {(-t, -half(t)) for t in (1, 3, 4)} == odd_pts))
out.append(("C f(0)=0 so odd extension is possible", half(0) == 0))
out.append(("C even piece formulas: y=-2x on [-1,0], y=-2x? -> check y(-1)=2, y=2x+8 at -4 = 0",
            (-2*(-1)) == 2 and (2*(-4) + 8) == 0 and (2*(-3) + 8) == 2))
out.append(("C odd pieces: y=2x on [-1,0], y=-2 on [-3,-1], y=-2x-8 on [-4,-3]",
            2*(-1) == -2 and (-2*(-3) - 8) == -2 and (-2*(-4) - 8) == 0))

# Practice
out.append(("(a) even", kind(x**6 - 3*x**2 + 7) == 'even'))
out.append(("(b) odd", kind(4*x**3 - x) == 'odd'))
out.append(("(c) neither", kind(x**5 + x**4) == 'neither'))
out.append(("(c) f(1)=2, f(-1)=0", (x**5 + x**4).subs(x, 1) == 2 and (x**5 + x**4).subs(x, -1) == 0))
out.append(("(d) odd", kind(x**3 / (x**2 + 4)) == 'odd'))
out.append(("(e) x|x| odd", kind(x*sp.Abs(x)) == 'odd'))
out.append(("(f) sqrt(4-x^2) even, domain [-2,2]", kind(sp.sqrt(4 - x**2)) == 'even'))
# (g) facts
f2 = 5; out.append(("(g) odd f(2)=5 -> f(-2)=-5", -f2 == -5))
gm4 = -3; out.append(("(g) even g(-4)=-3 -> g(4)=-3", gm4 == -3))
out.append(("(g) odd h(0): h(0) = -h(0) -> 0", sp.solve(sp.Symbol('h0') + sp.Symbol('h0'), sp.Symbol('h0')) == [0]))
# (h) graphs
out.append(("(h) A x^3-4x odd", kind(x**3 - 4*x) == 'odd'))
out.append(("(h) B x^2+x-2 neither", kind(x**2 + x - 2) == "neither"))
out.append(("(h) C 4/(x^2+1) even", kind(4/(x**2 + 1)) == 'even'))
out.append(("(h) B axis x=-1/2, not through origin", sp.solve(sp.diff(x**2 + x - 2, x), x) == [sp.Rational(-1, 2)] and (x**2 + x - 2).subs(x, 0) != 0))

for name, ok in out:
    print(ok, name)
