"""GE.12.6 verification: Euler line and Napoleon's theorem (O, G, H recomputed independently with sympy)."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sympy import sqrt, Rational as Q, Point, Triangle, simplify, nsimplify, Line
from geo import dist

def OGH(A, B, C):
    t = Triangle(Point(*A), Point(*B), Point(*C))
    return t.circumcenter, t.centroid, t.orthocenter

def outer_center(P, Q_, R):
    """exact center of the equilateral triangle on PQ, on the side away from R"""
    P, Q_, R = Point(*P), Point(*Q_), Point(*R)
    M = (P + Q_) / 2; d = Q_ - P; L = sqrt(d.x**2 + d.y**2)
    n = Point(-d.y / L, d.x / L)
    if ((R - M).x * n.x + (R - M).y * n.y) > 0:
        n = Point(-n.x, -n.y)
    h = L / (2 * sqrt(3))
    return Point(M.x + n.x * h, M.y + n.y * h)

out = []
# key Euler figure A(0,0) B(10,0) C(7,6)
O, G, H = OGH((0, 0), (10, 0), (7, 6))
out.append(('fig O G H', O == Point(5, Q(5, 4)) and G == Point(Q(17, 3), 2) and H == Point(7, Q(7, 2))))
out.append(('fig collinear', Point.is_collinear(O, G, H, Point(Q(17, 5), Q(-11, 20)), Point(Q(42, 5), Q(203, 40)))))
# Napoleon figure A(0,0) B(7,0) C(2,4)
A, B, C = (0, 0), (7, 0), (2, 4)
Z = outer_center(A, B, C); X = outer_center(B, C, A); Y = outer_center(C, A, B)
s = [simplify(X.distance(Y)**2), simplify(Y.distance(Z)**2), simplify(Z.distance(X)**2)]
out.append(('Napoleon fig equilateral', simplify(s[0] - s[1]) == 0 and simplify(s[1] - s[2]) == 0))
out.append(('Napoleon fig coords', abs(float(Z.y) + 2.0207) < 1e-4 and abs(float(X.x) - 5.6547) < 1e-4 and abs(float(Y.x) + 0.1547) < 1e-4))
# Example A
O, G, H = OGH((0, 0), (12, 0), (8, 8))
out.append(('Ex A', O == Point(6, 2) and G == Point(Q(20, 3), Q(8, 3)) and H == Point(8, 4)))
out.append(('Ex A ratio', simplify(G.distance(H) - 2 * O.distance(G)) == 0 and Line(O, H).equation() is not None and (H.y - O.y) / (H.x - O.x) == 1 and O.y == O.x - 4))
# Example B
O, G = Point(1, 2), Point(3, 1); H = 3 * G - 2 * O
out.append(('Ex B', H == Point(7, -1) and O.distance(H) == 3 * sqrt(5)))
# Example C
A, B, C = (0, 0), (6, 0), (0, 6)
Z = outer_center(A, B, C); Y = outer_center(C, A, B); X = outer_center(B, C, A)
out.append(('Ex C centers', Z == Point(3, -sqrt(3)) and Y == Point(-sqrt(3), 3) and simplify(X.x - 3 - sqrt(3)) == 0 and simplify(X.y - 3 - sqrt(3)) == 0))
sides = [simplify(Z.distance(Y)**2), simplify(Z.distance(X)**2), simplify(Y.distance(X)**2)]
out.append(('Ex C equilateral', all(simplify(t - (24 + 12 * sqrt(3))) == 0 for t in sides) and simplify(sqrt(24 + 12 * sqrt(3)) - sqrt(2) * (3 + sqrt(3))) == 0))
# (a)
out.append(('(a)', (2 * 4, 4 + 8) == (8, 12)))
# (b)
O, G = Point(2, -1), Point(4, 1); out.append(('(b)', 3 * G - 2 * O == Point(8, 5)))
# (c)
H, G = Point(7, 9), Point(5, 5); out.append(('(c)', (3 * G - H) / 2 == Point(4, 3)))
# (d)
O, G, H = OGH((0, 0), (10, 0), (2, 6))
out.append(('(d)', O == Point(5, Q(5, 3)) and G == Point(4, 2) and H == Point(2, Q(8, 3))))
ln = Line(O, H); out.append(('(d) line', ln.slope == Q(-1, 3) and ln.contains(Point(0, Q(10, 3))) and ln.contains(G)))
# (e) isosceles: O, G, H on the axis of symmetry (numeric example 5,5,6)
O, G, H = OGH((0, 0), (6, 0), (3, 4)); out.append(('(e)', O.x == G.x == H.x == 3))
O, G, H = OGH((0, 0), (2, 0), (1, sqrt(3))); out.append(('(e) equilateral', simplify(O.distance(H)) == 0))
# (f)
out.append(('(f)', [simplify(sv / (2 * sqrt(3))) for sv in (6, 8, 10)] == [sqrt(3), 4 * sqrt(3) / 3, 5 * sqrt(3) / 3]))
# (g)
A, B, C = (0, 0), (3, 0), (0, 3)
Z = outer_center(A, B, C); Y = outer_center(C, A, B); X = outer_center(B, C, A)
out.append(('(g) centers', Z == Point(Q(3, 2), -sqrt(3) / 2) and Y == Point(-sqrt(3) / 2, Q(3, 2)) and simplify(X.x - Q(3, 2) - sqrt(3) / 2) == 0))
sides = [simplify(Z.distance(Y)**2), simplify(Z.distance(X)**2), simplify(Y.distance(X)**2)]
out.append(('(g) side', all(simplify(t - (6 + 3 * sqrt(3))) == 0 for t in sides) and abs(float(sqrt(6 + 3 * sqrt(3))) - 3.35) < 0.005
            and simplify(sqrt(6 + 3 * sqrt(3)) - sqrt(2) / 2 * (3 + sqrt(3))) == 0))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
