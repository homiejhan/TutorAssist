# P1.6.5 Rolling — energy and force solutions from statements; slipping solved by time-stepping-free algebra
from math import isclose, sqrt, sin, cos, radians
import sympy as sp
g = 9.8
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 5))
def v_roll(h, beta): return sqrt(2*g*h/(1 + beta))
# general K = 1/2 (1+beta) M v^2 symbolic
M, R, v, b = sp.symbols('M R v beta', positive=True)
print("K formula", sp.simplify(sp.Rational(1, 2)*M*v**2 + sp.Rational(1, 2)*b*M*R**2*(v/R)**2 - sp.Rational(1, 2)*(1 + b)*M*v**2) == 0)
# A
ok("A sphere 4.58", v_roll(1.5, 0.4), 4.58); ok("A slide 5.42", sqrt(2*g*1.5), 5.42); ok("A rot frac 29%", 0.4/1.4, 0.29, 0.02)
# B
ok("B hoop 3.83", v_roll(1.5, 1), 3.83); ok("B disk 4.43", v_roll(1.5, 0.5), 4.43); ok("B sphere 4.58", v_roll(1.5, 0.4), 4.58)
ok("B sphere frac 2/7", 0.4/1.4, 2/7)
# C: solve force + torque equations
a, f, al = sp.symbols('a f alpha'); Mv, Rv, th = 2.0, 0.1, radians(30)
sol = sp.solve([Mv*g*sin(th) - f - Mv*a, f*Rv - 0.5*Mv*Rv**2*al, a - Rv*al], [a, f, al])
ok("C a 3.27", sol[a], 3.27); ok("C f 3.27", sol[f], 3.27); N = Mv*g*cos(th); ok("C N 17.0", N, 17.0); ok("C mu 0.192", sol[f]/N, 0.192)
# D: bowling ball, v0 = 8, mu 0.20
v0, mu = 8.0, 0.20; t = sp.symbols('t')
ts = sp.solve(sp.Eq(v0 - mu*g*t, sp.Rational(5, 2)*mu*g*t), t)[0]
vf = v0 - mu*g*ts
ok("D t 1.17", ts, 1.17); ok("D vf 5.71", vf, 5.71); ok("D 5/7 v0", vf/v0, 5/7)
Ki = 0.5*v0**2; Kf = 0.5*1.4*float(vf)**2; ok("D Kf 22.9", Kf, 22.9); ok("D lost 2/7", (Ki - Kf)/Ki, 2/7)
# (a)
I = 0.5*2*0.01; ok("a w 30", 3/0.1, 30); ok("a K 13.5", 0.5*2*9 + 0.5*I*900, 13.5); ok("a Krot 4.5", 0.5*I*900, 4.5)
# (b)
ok("b 4.43", v_roll(2.0, 1), 4.43)
# (c) ranking by beta
order = sorted([("box", 0), ("solid sphere", 0.4), ("solid cylinder", 0.5), ("hollow sphere", 2/3)], key=lambda p: -v_roll(1, p[1]))
print("c order", [p[0] for p in order] == ["box", "solid sphere", "solid cylinder", "hollow sphere"])
# (d)
a = g*sin(radians(20))/1.4; ok("d a 2.39", a, 2.39); ok("d t 1.58", sqrt(2*3/a), 1.58)
# (e)
ok("e h 1.14", 1.4*16/(2*g), 1.14); ok("e block 0.816", 16/(2*g), 0.816)
# (f)
ok("f h x4 -> v x2", v_roll(4, 0.5)/v_roll(1, 0.5), 2)
# (g) conceptual + numeric: solid sphere faster at every height
print("g solid faster", v_roll(1, 0.4) > v_roll(1, 2/3))
# (h)
v0, mu = 7.0, 0.10
ts = float(sp.solve(sp.Eq(v0 - mu*g*t, sp.Rational(5, 2)*mu*g*t), t)[0]); vf = v0 - mu*g*ts
ok("h vf 5.00", vf, 5.0); ok("h t 2.04", ts, 2.04)
