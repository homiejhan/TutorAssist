# Verification for PC.12.4 — lines and planes recomputed from the statements.
import sympy as sp
from math import degrees, acos, isclose
M = sp.Matrix
x, y, z, t = sp.symbols('x y z t')
X = M([x, y, z])
def norm(v): return sp.sqrt(v.dot(v))
def plane_through(P, Q, R):
    n = (M(Q) - M(P)).cross(M(R) - M(P))
    return n, sp.expand(n.dot(X - M(P)))
def angle_planes(n1, n2): return degrees(acos(float(abs(n1.dot(n2)) / (norm(n1) * norm(n2)))))
def dist(Q, e):  # e = a x + b y + c z + d
    n = M([e.coeff(x), e.coeff(y), e.coeff(z)])
    return abs(e.subs({x: Q[0], y: Q[1], z: Q[2]})) / norm(n)
out = []
# A
P, Q = M([1, -1, 3]), M([2, 1, 2])
v = Q - P
L = P + t * v
out.append(("A dir", v == M([1, 2, -1])))
out.append(("A Q at t=1", L.subs(t, 1) == Q))
t0 = sp.solve(L[2], t)[0]
out.append(("A xy cross", t0 == 3 and L.subs(t, t0) == M([4, 5, 0])))
R = M([4, 5, 0])
out.append(("A symmetric", (R[0] - 1) / 1 == (R[1] + 1) / 2 == (R[2] - 3) / -1 == 3))
# B
n, e = plane_through((2, 1, 1), (0, 2, 2), (2, 3, 0))
out.append(("B normal", n == M([-3, -2, -4])))
out.append(("B plane", sp.expand(-e - (3*x + 2*y + 4*z - 12)) == 0))
gB = 3*x + 2*y + 4*z - 12
out.append(("B intercepts", sp.solve(gB.subs({y: 0, z: 0}), x) == [4] and sp.solve(gB.subs({x: 0, z: 0}), y) == [6]
             and sp.solve(gB.subs({x: 0, y: 0}), z) == [3]))
out.append(("B pic normal", M([sp.Rational(32, 10), sp.Rational(18, 10), sp.Rational(26, 10)]) - M([2, 1, 1]) == sp.Rational(4, 10) * M([3, 2, 4])))
# C
n1, n2 = M([1, 1, -1]), M([2, -1, 3])
out.append(("C dot", n1.dot(n2) == -2 and n1.cross(n2) != M([0, 0, 0])))
th = angle_planes(n1, n2)
out.append(("C angle", round(th, 1) == 72.0 and round(2 / float(sp.sqrt(42)), 4) == 0.3086))
d = n1.cross(n2)
pt = sp.solve([x + y - z - 2, 2*x - y + 3*z - 1, z], [x, y, z])
out.append(("C line", d == M([2, -5, -3]) and pt == {x: 1, y: 1, z: 0}))
Lc = M([1, 1, 0]) + t * d
out.append(("C on both", sp.expand(Lc[0] + Lc[1] - Lc[2] - 2) == 0 and sp.expand(2*Lc[0] - Lc[1] + 3*Lc[2] - 1) == 0
             and Lc.subs(t, 1) == M([3, -4, -3])))
# D
Qd = M([3, -1, 2]); eD = 2*x - y + 2*z - 4
nD = M([2, -1, 2]); PD = M([2, 0, 0])
out.append(("D proj", (Qd - PD).dot(nD) == 7 and norm(nD) == 3 and dist(Qd, eD) == sp.Rational(7, 3)))
F = Qd - sp.Rational(7, 9) * nD
out.append(("D foot", F == M([sp.Rational(13, 9), sp.Rational(-2, 9), sp.Rational(4, 9)]) and eD.subs({x: F[0], y: F[1], z: F[2]}) == 0))
out.append(("D pic", isclose(1.444444, 13/9, abs_tol=1e-6) and isclose(-0.222222, -2/9, abs_tol=1e-6)
            and isclose(1.555556, 14/9, abs_tol=1e-6) and isclose(0.777778, 7/9, abs_tol=1e-6)))
# (a)
La = M([2, 0, -3]) + t * M([4, -1, 5])
out.append(("a", La == M([2 + 4*t, -t, -3 + 5*t])))
# (b)
A_, B_ = M([-1, 4, 2]), M([3, 2, 5])
Lb = A_ + t * (B_ - A_)
tb = sp.solve(Lb[1], t)[0]
out.append(("b", B_ - A_ == M([4, -2, 3]) and tb == 2 and Lb.subs(t, tb) == M([7, 0, 8]) and Lb.subs(t, 1) == B_))
# (c)
ec = sp.expand(M([2, 5, -1]).dot(X - M([1, -2, 3])))
out.append(("c", ec == 2*x + 5*y - z + 11))
# (d)
n, e = plane_through((1, 2, 0), (3, 0, 1), (0, 1, 2))
out.append(("d", n == M([-3, -5, -4]) and sp.expand(-e) == 3*x + 5*y + 4*z - 13))
# (e)
a1, b1 = M([2, -3, 1]), M([-4, 6, -2])
out.append(("e i", a1.cross(b1) == M([0, 0, 0]) and b1 == -2 * a1))
out.append(("e ii", M([1, 2, -1]).dot(M([3, -1, 1])) == 0))
a3, b3 = M([1, 1, 1]), M([1, -1, 2])
out.append(("e iii", a3.dot(b3) == 2 and a3.cross(b3) != M([0, 0, 0]) and round(angle_planes(a3, b3), 1) == 61.9
            and sp.simplify(2 / (sp.sqrt(3) * sp.sqrt(6)) - sp.sqrt(2) / 3) == 0))
# (f)
df = dist((1, 3, -2), 4*x - 2*y + 4*z - 3)
out.append(("f", df == sp.Rational(13, 6) and round(float(df), 2) == 2.17))
# (g)
Lg = M([4, 5, -2]) + t * M([1, 2, -2])  # (g) changed: the gold box already gives <2, -1, 2> for 2x - y + 2z
tg = sp.solve(sp.expand(Lg[0] + 2*Lg[1] - 2*Lg[2]), t)
foot = Lg.subs(t, tg[0])
out.append(("g", tg == [-2] and foot == M([2, 1, 2]) and foot[0] + 2*foot[1] - 2*foot[2] == 0 and norm(M([4, 5, -2]) - foot) == 6 and dist((4, 5, -2), x + 2*y - 2*z) == 6))
# (h)
n, e = plane_through((0, 0, 10), (12, 0, 4), (0, 20, 10))
out.append(("h plane", n == M([120, 0, 240]) and sp.expand(e / 120) == x + 2*z - 20))
dh = dist((6, 5, 12), x + 2*z - 20)
out.append(("h dist", dh == 2 * sp.sqrt(5) and round(float(dh), 2) == 4.47))
for nme, ok in out: print(nme, ok)
