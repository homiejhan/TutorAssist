# P1.5.5 Rotational Equilibrium — solve each statics problem with sympy from the statement (ccw positive)
from math import isclose, sin, cos, radians
import sympy as sp
g = 9.8
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-9), round(got, 4))
def torque_sum(forces, axis):   # forces: list of (x, y, Fx, Fy); tau_z about (ax, ay)
    return sum((x-axis[0])*Fy - (y-axis[1])*Fx for x, y, Fx, Fy in forces)
# Example A: seesaw, pivot at x=0
x, N = sp.symbols('x N')
F = [(-1.6, 0, 0, -25*g), (x, 0, 0, -40*g), (0, 0, 0, -10*g), (0, 0, 0, N)]
sol = sp.solve([torque_sum(F, (0, 0)), sum(f[3] for f in F)], [x, N])
ok("A x 1.0", sol[x], 1.0); ok("A N 735", sol[N], 735)
Fn = [(a, b, c, d.subs(sol) if hasattr(d, 'subs') else d) for a, b, c, d in [(-1.6, 0, 0, -25*g), (1.0, 0, 0, -40*g), (0, 0, 0, -10*g), (0, 0, 0, N)]]
ok("A check about seat", torque_sum(Fn, (1.0, 0)) + 1, 1)
# Example B: beam 6 m, supports at 0 and 6
FL, FR = sp.symbols('FL FR')
F = [(0, 0, 0, FL), (6, 0, 0, FR), (3, 0, 0, -20*g), (2, 0, 0, -50*g)]
sol = sp.solve([torque_sum(F, (0, 0)), sum(f[3] for f in F)], [FL, FR])
ok("B FR 261", sol[FR], 261); ok("B FL 425", sol[FL], 425)
ok("B check right", sp.N(torque_sum([(a, b, c, sp.sympify(d).subs(sol)) for a, b, c, d in F], (6, 0))) + 1, 1)
# Example C: ladder foot (3,0), top (0,4), frictionless wall
Fw, Nn, f = sp.symbols('Fw Nn f')
m = 12
F = [(0, 4, Fw, 0), (1.5, 2, 0, -m*g), (3, 0, 0, Nn), (3, 0, -f, 0)]
sol = sp.solve([torque_sum(F, (3, 0)), sum(q[2] for q in F), sum(q[3] for q in F)], [Fw, Nn, f])
ok("C Fw 44.1", sol[Fw], 44.1); ok("C N 117.6", sol[Nn], 117.6); ok("C f 44.1", sol[f], 44.1); ok("C mu 0.375", sol[f]/sol[Nn], 0.375)
ok("C check top", sp.N(torque_sum([(a, b, sp.sympify(c).subs(sol), sp.sympify(d).subs(sol)) for a, b, c, d in F], (0, 4))) + 1, 1)
# (a)
ok("a 1.00", 30*1.5/45, 1.0)
# (b) pivot at 0.40, stick weight at 0.50, mass at position p
p = sp.symbols('p'); sol = sp.solve(torque_sum([(0.5, 0, 0, -0.2*g), (p, 0, 0, -0.3*g)], (0.4, 0)), p)[0]
ok("b mark 33.3 cm", 100*sol, 33.3)
# (c)
F1, F2 = sp.symbols('F1 F2')
F = [(0, 0, 0, F1), (3, 0, 0, F2), (2, 0, 0, -30*g), (4, 0, 0, -20*g)]
sol = sp.solve([torque_sum(F, (0, 0)), sum(q[3] for q in F)], [F1, F2])
ok("c F2 457", sol[F2], 457); ok("c F1 32.7", sol[F1], 32.7)
# (d) sign: hinge at (0,0), cable from (1.5,0) toward (0, 1.5 tan30) => direction 150 deg
T, Hx, Hy = sp.symbols('T Hx Hy')
F = [(1.5, 0, T*cos(radians(150)), T*sin(radians(150))), (0.75, 0, 0, -4*g), (1.5, 0, 0, -10*g), (0, 0, Hx, Hy)]
sol = sp.solve([torque_sum(F, (0, 0)), sum(q[2] for q in F), sum(q[3] for q in F)], [T, Hx, Hy])
ok("d T 235", sol[T], 235); ok("d Hx 204", sol[Hx], 204); ok("d Hy 19.6", sol[Hy], 19.6)
ok("d diagram cable top 0.866", 1.5*sp.tan(sp.pi/6), 0.866)
# (e) ladder 4 m at 60 deg, foot at (2,0), top (0, 3.464)
L, m = 4.0, 15
fx, top = L*cos(radians(60)), L*sin(radians(60))
F = [(0, top, Fw, 0), (fx/2, top/2, 0, -m*g), (fx, 0, 0, Nn), (fx, 0, -f, 0)]
sol = sp.solve([torque_sum(F, (fx, 0)), sum(q[2] for q in F), sum(q[3] for q in F)], [Fw, Nn, f])
ok("e Fw 42.4", sol[Fw], 42.4); ok("e f 42.4", sol[f], 42.4); ok("e N 147", sol[Nn], 147); ok("e mu 0.289", sol[f]/sol[Nn], 0.289)
# (f)
m1, d1 = 20, 1.2; ok("f half distance", (m1*d1/(2*m1))/d1, 0.5)
# (g) conceptual: zero net torque <-> constant omega (Newton's first law in rotational form, CED 5.5)
print("g conceptual", True)
# (h) diving board
Fb, Ff = sp.symbols('Fb Ff')
F = [(0, 0, 0, Fb), (1, 0, 0, Ff), (1.5, 0, 0, -20*g), (3, 0, 0, -60*g)]
sol = sp.solve([torque_sum(F, (1, 0)), sum(q[3] for q in F)], [Fb, Ff])
ok("h Fb -1274", sol[Fb], -1274); ok("h Ff 2058", sol[Ff], 2058)
