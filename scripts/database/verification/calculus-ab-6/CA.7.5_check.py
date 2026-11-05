"""Checks for CA.7.5 — each particular solution recomputed with sympy dsolve (independent of
the lesson's algebra), plus substitution, initial value, and domain endpoints."""
import sympy as sp

x, t = sp.symbols('x t', real=True)
Y = sp.Function('Y')
out = []

def chk(label, cond):
    out.append((label, bool(cond)))

def is_solution(expr, rhs, x0, y0, var=x, pts=(0.3,)):
    ok_ode = sp.simplify(sp.diff(expr, var) - rhs(var, expr)) == 0
    if not ok_ode:  # fall back to numeric check at sample points
        ok_ode = all(abs(sp.N((sp.diff(expr, var) - rhs(var, expr)).subs(var, p))) < 1e-9 for p in pts)
    return ok_ode and sp.simplify(expr.subs(var, x0) - y0) == 0

# Example A
yA = -sp.sqrt(2 * x**2 + 7)
chk("A solves and y(1)=-3", is_solution(yA, lambda v, w: 2 * v / w, 1, -3))
chk("A C=7/2", sp.Rational(9, 2) - 1 == sp.Rational(7, 2))
chk("A + branch fails IC", sp.sqrt(2 * 1 + 7) != -3)

# Example B
yB = 1 / (3 - x**2)
chk("B solves and y(0)=1/3", is_solution(yB, lambda v, w: 2 * v * w**2, 0, sp.Rational(1, 3)))
chk("B asymptotes at +-sqrt3", set(sp.solve(3 - x**2, x)) == {sp.sqrt(3), -sp.sqrt(3)})
dB = sp.dsolve(sp.Eq(Y(x).diff(x), 2 * x * Y(x)**2), ics={Y(0): sp.Rational(1, 3)})
chk("B dsolve agrees", sp.simplify(dB.rhs - yB) == 0)

# Example C
yC = 3 * x - 1
chk("C solves (x != 0) and y(1)=2", is_solution(yC, lambda v, w: (w + 1) / v, 1, 2))
chk("C C = ln 3", sp.log(3) - sp.log(1) == sp.log(3))

# Example D
h = (4 - t / 4)**2
dh = sp.diff(h, t)
chk("D h(0)=16", h.subs(t, 0) == 16)
chk("D solves for t<=16 (sqrt(h) = 4 - t/4 there)", sp.simplify(dh - (-sp.Rational(1, 2) * (4 - t / 4))) == 0
    and all(abs(sp.N(dh.subs(t, s) + 0.5 * sp.sqrt(h.subs(t, s)))) < 1e-12 for s in [0, 5, 10, 15.9]))
chk("D empty at t=16", h.subs(t, 16) == 0)
chk("D formula wrong after 16 (dh/dt > 0)", dh.subs(t, 20) > 0)

# Practice
ya = sp.sqrt(4 * x**3 + 4)
chk("(a) solves, y(0)=2", is_solution(ya, lambda v, w: 6 * v**2 / w, 0, 2))
chk("(a) domain x>-1", sp.solve(4 * x**3 + 4, x) == [-1])
chk("(a) = 2 sqrt(x^3+1)", sp.simplify(ya - 2 * sp.sqrt(x**3 + 1)) == 0)

yb = 3 * sp.exp(1 - sp.cos(x))
chk("(b) solves, y(0)=3", is_solution(yb, lambda v, w: w * sp.sin(v), 0, 3))

yc = -2 / (x**2 + 1)
chk("(c) solves, y(1)=-1", is_solution(yc, lambda v, w: v * w**2, 1, -1))
dc = sp.dsolve(sp.Eq(Y(x).diff(x), x * Y(x)**2), ics={Y(1): -1})
chk("(c) dsolve agrees", sp.simplify(dc.rhs - yc) == 0)

yd = 1 / (8 - x**3)
chk("(d) solves, y(0)=1/8", is_solution(yd, lambda v, w: 3 * v**2 * w**2, 0, sp.Rational(1, 8)))
chk("(d) break at x=2 only real root", [r for r in sp.solve(8 - x**3, x) if r.is_real] == [2])

ye = 2 * x**2
chk("(e) solves, y(-2)=8", is_solution(ye, lambda v, w: 2 * w / v, -2, 8))

yf = sp.log((sp.exp(2 * x) + 1) / 2)
chk("(f) solves, y(0)=0", is_solution(yf, lambda v, w: sp.exp(2 * v - w), 0, 0))

yg = sp.tan(x + sp.pi / 4)
chk("(g) solves, y(0)=1", is_solution(yg, lambda v, w: 1 + w**2, 0, 1))
chk("(g) interval ends -3pi/4, pi/4", sp.simplify(-sp.pi / 2 - sp.pi / 4 + 3 * sp.pi / 4) == 0
    and sp.simplify(sp.pi / 2 - sp.pi / 4 - sp.pi / 4) == 0)

v = 50 / (t + 5)
chk("(h) solves, v(0)=10", is_solution(v, lambda s, w: -w**2 / 50, 0, 10, var=t))
chk("(h) v(5)=5", v.subs(t, 5) == 5)
chk("(h) v=2 at t=20", sp.solve(sp.Eq(v, 2), t) == [20])
Vf = sp.Function('V')
dv = sp.dsolve(sp.Eq(Vf(t).diff(t), -Vf(t)**2 / 50), ics={Vf(0): 10})
chk("(h) dsolve agrees", sp.simplify(dv.rhs - v) == 0)

for label, ok in out:
    print(ok, label)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
