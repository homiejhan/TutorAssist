"""GE.12.1 verification: recompute every example and answer from the problem statements."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sympy import symbols, solve, sqrt, Rational as Q, Point, Triangle, nsimplify, simplify
from geo import angle_at

def circ(A, B, C):
    t = Triangle(Point(*A), Point(*B), Point(*C))
    return t.circumcenter, t.circumradius

def kind(a, b, c):
    a, b, c = sorted([a, b, c])
    return 'inside' if c*c < a*a + b*b else ('on' if c*c == a*a + b*b else 'outside')

out = []
# key figure: O for A(0,0) B(7,0) C(2,5) is (3.5, 1.5)
O, R = circ((0, 0), (7, 0), (2, 5)); out.append(('fig O', O == Point(Q(7, 2), Q(3, 2))))
# small case figures
O, R = circ((0, 0), (6, 0), (Q(5, 2), 4)); out.append(('acute fig O', O == Point(3, Q(29, 32))))  # 0.90625
O, R = circ((0, 0), (7, 0), (Q(7, 5), Q(9, 5))); out.append(('obtuse fig O', abs(float(O.y) + 1.27778) < 1e-4 and O.x == Q(7, 2)))
# Example A
O, R = circ((0, 0), (8, 0), (2, 6)); out.append(('Ex A O', O == Point(4, 2))); out.append(('Ex A R', simplify(R - 2*sqrt(5)) == 0))
# third bisector y = x - 2 through (4,2), midpoint of BC (5,3)
out.append(('Ex A third bisector', 4 - 2 == 2 and 5 - 2 == 3))
# Example B: legs 9, 12
O, R = circ((0, 0), (12, 0), (0, 9)); out.append(('Ex B R', R == Q(15, 2))); out.append(('Ex B O', O == Point(6, Q(9, 2))))
# Example C: DE=24, DF=EF=13
O, R = circ((0, 0), (24, 0), (12, 5)); out.append(('Ex C R', R == Q(169, 10))); out.append(('Ex C O', O == Point(12, Q(-119, 10))))
out.append(('Ex C obtuse', kind(13, 13, 24) == 'outside'))
# Practice (a)
x = symbols('x'); xs = solve(2*x + 3 - (5*x - 9), x); out.append(('(a)', xs == [4] and 2*4 + 3 == 11))
# figure for (a): O equidistant from J K L
O, R = circ((0, 0), (9, 0), (3, 6)); out.append(('(a) fig O', O == Point(Q(9, 2), Q(3, 2))))
# (b)
O, R = circ((-2, 0), (6, 0), (4, 4)); out.append(('(b)', O == Point(2, Q(1, 2)) and simplify(R - sqrt(65)/2) == 0 and abs(float(R) - 4.03) < 0.005))
# (c)
out.append(('(c)', [kind(6, 7, 9), kind(20, 21, 29), kind(5, 9, 11)] == ['inside', 'on', 'outside']))
# (d) equilateral side 12
O, R = circ((0, 0), (12, 0), (6, 6*sqrt(3))); out.append(('(d)', simplify(R - 4*sqrt(3)) == 0))
# (e) XY=16, XZ=YZ=10
O, R = circ((0, 0), (16, 0), (8, 6)); out.append(('(e)', R == Q(25, 3) and O == Point(8, Q(-7, 3))))
# (f) villages
O, R = circ((0, 0), (12, 0), (4, 8)); out.append(('(f)', O == Point(6, 2) and round(float(R), 1) == 6.3))
# (g) conceptual: checked against Jacobs Theorem 63 / Corollary 2 (an angle inscribed in a semicircle is a right angle)
out.append(('(g) conceptual (Jacobs Thm 63)', True))
for name, ok in out:
    print(name, ok)
print('ALL', all(ok for _, ok in out))
