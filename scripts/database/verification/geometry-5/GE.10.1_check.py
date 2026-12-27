# GE.10.1 verification: recompute from the problem statements with coordinates / sympy.
import math
from sympy import symbols, solve, sqrt, Rational, nsimplify, simplify

def tri(p, q):
    """Right triangle ACB, altitude CD, AD=p, DB=q. Return lengths from coordinates."""
    A = (0.0, 0.0); B = (p + q, 0.0)
    # C on circle with diameter AB, directly above D=(p,0)
    h = math.sqrt(p * q)  # independent: from circle (x-(p+q)/2)^2+y^2=((p+q)/2)^2 at x=p
    r = (p + q) / 2
    h2 = math.sqrt(r**2 - (p - r)**2)
    C = (p, h2)
    d = lambda P, Q: math.dist(P, Q)
    # right angle at C?
    v1 = (A[0]-C[0], A[1]-C[1]); v2 = (B[0]-C[0], B[1]-C[1])
    assert abs(v1[0]*v2[0] + v1[1]*v2[1]) < 1e-9
    return dict(CD=h2, AC=d(A, C), BC=d(B, C), AB=p+q)

ok = lambda a, b: abs(a - b) < 1e-9
# Example A: AD=4, DB=9 -> CD = 6
t = tri(4, 9); print(ok(t['CD'], 6))
print(ok(t['AC']**2 + t['BC']**2, 169))
# Example B: AB=16, AD=4 -> AC=8, CD=4sqrt3
t = tri(4, 12); print(ok(t['AC'], 8), ok(t['CD'], 4*math.sqrt(3)))
# Example C: BC=6, DB=4 -> AD = x
x = symbols('x', positive=True)
sol = solve(sqrt((x+4)*4) - 6, x); print(sol == [5])
t = tri(5, 4); print(ok(t['BC'], 6), ok(t['CD']**2, 20))
# Practice
# (a) geometric means
print(ok(math.sqrt(5*20), 10), ok(math.sqrt(3*8), 2*math.sqrt(6)))
# (b) similarity order -- check angle equality numerically with figure P(0,0) R(6.5,0) Q(2,3) S(2,0)
def ang(P, V, Q):
    a = (P[0]-V[0], P[1]-V[1]); b = (Q[0]-V[0], Q[1]-V[1])
    return math.degrees(math.acos((a[0]*b[0]+a[1]*b[1])/math.hypot(*a)/math.hypot(*b)))
P, R, Q, S = (0,0), (6.5,0), (2,3), (2,0)
# PSQ ~ PQR ~ QSR : angles at corresponding vertices equal
print(ok(ang(S,P,Q), ang(Q,P,R)) and ok(ang(P,S,Q), ang(P,Q,R)) and ok(ang(P,Q,S), ang(Q,R,P)))
print(ok(ang(S,Q,R), ang(Q,P,R)) and ok(ang(Q,S,R), ang(P,Q,R)) and ok(ang(Q,R,S), ang(P,R,Q)))
print(ok(2/3, 3/4.5))  # PS/QS = QS/SR
# (c),(d)
t = tri(3, 12); print(ok(t['CD'], 6), ok(t['AC'], 3*math.sqrt(5)), ok(t['BC'], 6*math.sqrt(5)))
# (e) CD=8, AD=4 -> DB
q = symbols('q', positive=True)
DB = solve(sqrt(4*q) - 8, q)[0]; print(DB == 16, tri(4, 16)['CD'] == 8.0, 4 + DB == 20)
# (f) BC=10, AB=25 -> DB=4, AD=21, CD=2sqrt21
DB = solve(sqrt(25*q) - 10, q)[0]; t = tri(25 - DB, DB)
print(DB == 4, ok(t['BC'], 10), ok(t['CD'], 2*math.sqrt(21)))
# (g) AC=12, DB=10
sol = solve(sqrt(x*(x+10)) - 12, x); print(sol == [8], ok(tri(8, 10)['AC'], 12))
# (h) post 9, foot 6 from one end
DB = solve(sqrt(6*q) - 9, q)[0]; t = tri(6, float(DB))
print(DB == Rational(27, 2), ok(t['AB'], 19.5), ok(t['AC'], 3*math.sqrt(13)), round(t['AC'], 1) == 10.8)
