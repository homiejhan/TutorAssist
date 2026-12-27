"""GE.12.5 verification: Ceva's theorem. Concurrency checked geometrically (actual line intersections), ratios with Fractions."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from fractions import Fraction as F
from sympy import symbols, solve, Rational as Q
from geo import along, inter, tri_sss, dist

def concurrent(A, B, C, tx, ty, tz, tol=1e-9):
    """tx = AX/AB, ty = BY/BC, tz = CZ/CA; returns True if AY, BZ, CX meet in one point."""
    X, Y, Z = along(A, B, tx), along(B, C, ty), along(C, A, tz)
    P1, P2 = inter(A, Y, B, Z), inter(A, Y, C, X)
    return dist(P1, P2) < tol

def ceva(ax, xb, by, yc, cz, za):
    return F(ax, 1) / xb * F(by, 1) / yc * F(cz, 1) / za

out = []
# key figure (masses 2,3,4)
A, B, C = (0, 0), (10, 0), (3.5, 7)
out.append(('key product', F(3, 2) * F(4, 3) * F(1, 2) == 1))
out.append(('key concurrent', concurrent(A, B, C, 0.6, 4/7, 1/3)))
# proof figure: BD and CE parallel to AY, D on line CX, E on line BZ
X, Y, Z = (6, 0), along(B, C, 4/7), along(C, A, 1/3)
D, E = (6.7407, -2.0741), (1.0556, 5.4444)
cross = lambda u, v: u[0]*v[1] - u[1]*v[0]
ay = (Y[0]-A[0], Y[1]-A[1])
out.append(('proof BD || AY', abs(cross(ay, (D[0]-B[0], D[1]-B[1]))) < 1e-3))
out.append(('proof CE || AY', abs(cross(ay, (E[0]-C[0], E[1]-C[1]))) < 1e-3))
# Example A
cz = symbols('cz'); s = solve(Q(3, 5)*Q(6, 3)*cz/6 - 1, cz)[0]
out.append(('Ex A', s == 5))
A, B, C = tri_sss(8, 9, 11); out.append(('Ex A fig concurrent', concurrent(A, B, C, 3/8, 6/9, 5/11)))
out.append(('Ex A masses', 5*3 == 3*5 and 3*6 == 6*3 and 6*5 == 5*6))
# Example B
out.append(('Ex B (i)', ceva(2, 6, 3, 4, 8, 2) == 1))
out.append(('Ex B (ii)', ceva(5, 4, 6, 6, 5, 4) == F(25, 16)))
A, B, C = tri_sss(8, 7, 10); out.append(('Ex B (i) fig', concurrent(A, B, C, 2/8, 3/7, 8/10)))
A, B, C = tri_sss(9, 12, 9); out.append(('Ex B (ii) fig not', not concurrent(A, B, C, 5/9, 6/12, 5/9, tol=1e-3)))
# Example C numbers: c=12, a=10, b=8
out.append(('Ex C', F(8, 10) * F(12, 8) * F(10, 12) == 1))
# (a)
yc = symbols('yc'); s = solve(Q(8, 4)*3/yc*Q(5, 6) - 1, yc)[0]; out.append(('(a)', s == 5))
# (b)
out.append(('(b)', ceva(6, 3, 4, 5, 5, 8) == 1))
# (c)
r = 1 / (F(2, 3) * F(5, 4)); out.append(('(c)', r == F(6, 5) and 22*F(6, 11) == 12 and 22*F(5, 11) == 10))
# (d) medians product 1
out.append(('(d)', ceva(1, 1, 1, 1, 1, 1) == 1))
# (e) bisectors in AB=12, BC=10, CA=8: geometric check that the bisector feet match
A, B, C = tri_sss(12, 10, 8)
ax, xb = F(12)*F(8, 18), F(12)*F(10, 18); by, yc_ = F(10)*F(12, 20), F(10)*F(8, 20); cz_, za = F(8)*F(10, 22), F(8)*F(12, 22)
out.append(('(e) values', (ax, xb, by, yc_, cz_, za) == (F(16, 3), F(20, 3), 6, 4, F(40, 11), F(48, 11))))
out.append(('(e) product', ax/xb*by/yc_*cz_/za == 1))
def ang(P, V, Q_):
    v1 = (P[0]-V[0], P[1]-V[1]); v2 = (Q_[0]-V[0], Q_[1]-V[1])
    return math.acos((v1[0]*v2[0]+v1[1]*v2[1])/(math.hypot(*v1)*math.hypot(*v2)))
Xp = along(A, B, float(ax)/12)
out.append(('(e) CX bisects C', abs(ang(A, C, Xp) - ang(Xp, C, B)) < 1e-9))
# (f) park: incircle tangent lengths, s=150
s_ = 150; tA, tB, tC = s_-100, s_-80, s_-120
out.append(('(f)', (tA, tB, tC) == (50, 70, 30) and ceva(tA, tB, tB, tC, tC, tA) == 1))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
