"""Checks for CA.7.2 — recompute every result from the problem statements."""
import sympy as sp

x, y = sp.symbols('x y', real=True)
out = []

def chk(label, cond):
    out.append((label, bool(cond)))

pts = [(-1, 1), (0, 1), (1, 1), (-1, 0), (0, 0), (1, 0), (-1, -1), (0, -1), (1, -1)]

# Example A: dy/dx = 2y - x table
F = 2 * y - x
table = {(1, -1): 3, (1, 0): 2, (1, 1): 1, (0, -1): 1, (0, 0): 0, (0, 1): -1, (-1, -1): -1, (-1, 0): -2, (-1, 1): -3}
chk("A table", all(F.subs({x: xx, y: yy}) == v for (yy, xx), v in table.items()))
chk("A zero along y = x/2", sp.simplify(F.subs(y, x / 2)) == 0)
chk("A steepest falling at (1,-1) = -3", min(F.subs({x: a, y: b}) for a, b in pts) == -3 and F.subs({x: 1, y: -1}) == -3)

# Example B matching (slope analysis): check zero sets and signs used in the text
f1, f2, f3 = x - 1, y + 1, -x * y
chk("B eq1 only x, zero at x=1", f1.free_symbols == {x} and sp.solve(f1, x) == [1])
chk("B eq1 negative left of 1", f1.subs(x, 0) < 0)
chk("B eq2 only y, zero at y=-1", f2.free_symbols == {y} and sp.solve(f2, y) == [-1])
chk("B eq3 zero on axes, sign Q1 neg, Q2 pos", f3.subs({x: 0}) == 0 and f3.subs({y: 0}) == 0
    and f3.subs({x: 1, y: 1}) < 0 and f3.subs({x: -1, y: 1}) > 0)
chk("B check at (1,1): 0, 2, -1", (f1.subs({x: 1, y: 1}), f2.subs({x: 1, y: 1}), f3.subs({x: 1, y: 1})) == (0, 2, -1))

# Example C: dy/dx = x(2 - y)
Y = sp.Function('Y')
G = x * (2 - y)
yp = G
ypp = sp.diff(G, x) + sp.diff(G, y) * yp
chk("C second derivative (2-y)(1-x^2)", sp.simplify(ypp - (2 - y) * (1 - x**2)) == 0)
chk("C at (0,0): y'=0, y''=2", G.subs({x: 0, y: 0}) == 0 and ypp.subs({x: 0, y: 0}) == 2)
sol = sp.dsolve(sp.Eq(Y(x).diff(x), x * (2 - Y(x))), ics={Y(0): 0})
chk("C formula y = 2 - 2e^{-x^2/2}", sp.simplify(sol.rhs - (2 - 2 * sp.exp(-x**2 / 2))) == 0)
chk("C limit 2", sp.limit(sol.rhs, x, sp.oo) == 2)
chk("C y''(0) = 2 from formula", sp.diff(sol.rhs, x, 2).subs(x, 0) == 2)
chk("C equilibrium y=2", G.subs(y, 2) == 0)
sol3 = sp.dsolve(sp.Eq(Y(x).diff(x), x * (2 - Y(x))), ics={Y(0): 3})
chk("C through (0,3) falls for x>0 and -> 2", sp.diff(sol3.rhs, x).subs(x, 1) < 0 and sp.limit(sol3.rhs, x, sp.oo) == 2)

# Common mistake: slope at (1,0) for 2y - x
chk("mistake slope at (1,0) = -1", F.subs({x: 1, y: 0}) == -1)

# (a) x + y - 1
Fa = x + y - 1
rows = {1: [-1, 0, 1], 0: [-2, -1, 0], -1: [-3, -2, -1]}
chk("(a) table", all([Fa.subs({x: xx, y: yy}) for xx in (-1, 0, 1)] == v for yy, v in rows.items()))

# (b) (x-2)(y+1)
Fb = (x - 2) * (y + 1)
chk("(b) zero set", set(sp.solve(Fb, x)) == {2} and set(sp.solve(Fb, y)) == {-1})
chk("(b) positive regions", Fb.subs({x: 3, y: 0}) > 0 and Fb.subs({x: 0, y: -2}) > 0
    and Fb.subs({x: 3, y: -2}) < 0 and Fb.subs({x: 0, y: 0}) < 0)

# (c) matching
P, Q, R = x / 2, 1 - y, x**2 - y
chk("(c) P only x zero on y-axis", P.free_symbols == {x} and sp.solve(P, x) == [0])
chk("(c) Q only y zero at y=1", Q.free_symbols == {y} and sp.solve(Q, y) == [1])
chk("(c) R zero on parabola", sp.solve(R, y) == [x**2])

# (d) y - 1
sd1 = sp.dsolve(sp.Eq(Y(x).diff(x), Y(x) - 1), ics={Y(0): 2}).rhs
sd2 = sp.dsolve(sp.Eq(Y(x).diff(x), Y(x) - 1), ics={Y(0): 0}).rhs
chk("(d) through (0,2) rises away, -> 1 to left", sp.limit(sd1, x, sp.oo) == sp.oo and sp.limit(sd1, x, -sp.oo) == 1)
chk("(d) through (0,0) falls away, -> 1 to left", sp.limit(sd2, x, sp.oo) == -sp.oo and sp.limit(sd2, x, -sp.oo) == 1)
chk("(d) slopes 1 and -1", (y - 1).subs(y, 2) == 1 and (y - 1).subs(y, 0) == -1)

# (e) y - 2x at (1,3)
Fe = y - 2 * x
Fe2 = sp.diff(Fe, x) + sp.diff(Fe, y) * Fe
chk("(e) y' = 1", Fe.subs({x: 1, y: 3}) == 1)
chk("(e) y'' = -1", Fe2.subs({x: 1, y: 3}) == -1)

# (f)
cands = {'x-y': x - y, 'x+y': x + y, 'xy': x * y, '-x-y': -x - y}
good = [n for n, f in cands.items()
        if sp.simplify(f.subs(y, -x)) == 0 and sp.diff(f, y) > 0]
chk("(f) only x + y", good == ['x+y'])

# (g) 3x^2: solutions differ by constants
Cc = sp.Symbol('C')
chk("(g) y = x^3 + C solves", sp.diff(x**3 + Cc, x) == 3 * x**2)

# (h) dT/dt = -0.2(T-20)
t, T = sp.symbols('t T', real=True)
H = -sp.Rational(1, 5) * (T - 20)
H2 = sp.diff(H, T) * H
chk("(h) equilibrium 20", sp.solve(H, T) == [20])
chk("(h) T'' = 0.04(T-20)", sp.simplify(H2 - sp.Rational(1, 25) * (T - 20)) == 0)
chk("(h) from 80: T'=-12, T''>0", H.subs(T, 80) == -12 and H2.subs(T, 80) > 0)
chk("(h) from 5: T'=3, T''<0", H.subs(T, 5) == 3 and H2.subs(T, 5) < 0)
Tf = sp.Function('Tf')
s80 = sp.dsolve(sp.Eq(Tf(t).diff(t), -sp.Rational(1, 5) * (Tf(t) - 20)), ics={Tf(0): 80}).rhs
chk("(h) limit 20", sp.limit(s80, t, sp.oo) == 20)

for label, ok in out:
    print(ok, label)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
