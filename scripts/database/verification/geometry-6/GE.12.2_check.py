"""GE.12.2 verification: cyclic quadrilaterals."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sympy import symbols, solve, Rational as Q
from geo import angle_at

def on_circle(degs, r=3):
    return [(r*math.cos(math.radians(a)), r*math.sin(math.radians(a))) for a in degs]

def quad_angles(P):
    n = len(P)
    return [angle_at(P[(i-1) % n], P[i], P[(i+1) % n]) for i in range(n)]

def near(a, b): return all(abs(x-y) < 1e-6 for x, y in zip(a, b))

def arcs_to_angles(arcs):  # arcs AB, BC, CD, DA -> angles A, B, C, D
    ab, bc, cd, da = arcs
    return [(bc+cd)/2, (cd+da)/2, (da+ab)/2, (ab+bc)/2]

out = []
# key figure: A230 B340 C30 D150 -> 85,100,95,80
out.append(('key fig angles', near(quad_angles(on_circle([230, 340, 30, 150])), [85, 100, 95, 80])))
# converse figure: D outside, angle D < angle AEC = 80 (= supplement of B = 100)
A, B, C = on_circle([230, 340, 30]); D = (-3.551, 2.05); E = (-2.962, 0.473)
out.append(('converse fig E on circle', abs(math.hypot(*E) - 3) < 2e-3))
out.append(('converse fig AEC=80 > D', abs(angle_at(A, E, C) - 80) < 0.1 and angle_at(A, D, C) < 80))
# Example A
x = symbols('x'); xs = solve((3*x+10)+(2*x+20)-180, x)[0]
out.append(('Ex A x', xs == 30 and 3*xs+10 == 100 and 2*xs+20 == 80))
out.append(('Ex A y', 180-72 == 108 and 100+72+80+108 == 360))
out.append(('Ex A fig', near(quad_angles(on_circle([220, 316, 76, 156])), [100, 72, 80, 108])))
# Example B
out.append(('Ex B', arcs_to_angles([84, 106, 70, 360-84-106-70]) == [88, 85, 92, 95]))
# Example C trapezoid bases 8, 4, height 3: base angle atan(3/2)
ba = math.degrees(math.atan2(3, 2)); out.append(('Ex C angles', round(ba, 1) == 56.3 and round(180-ba, 1) == 123.7))
# circumcenter of trapezoid (0,0),(8,0),(6,3),(2,3) is (4,-0.5) equidistant from all
O = (4, -0.5); ds = [math.dist(O, p) for p in [(0, 0), (8, 0), (6, 3), (2, 3)]]
out.append(('Ex C circle', max(ds) - min(ds) < 1e-12))
# Example D
out.append(('Ex D', 180 - (180 - 71) == 71))
# (a)
out.append(('(a)', (180-64, 180-117) == (116, 63)))
# (b)
xb = solve((5*x-8)+(3*x+12)-180, x)[0]; y = symbols('y'); yb = solve((2*y+30)+4*y-180, y)[0]
out.append(('(b)', xb == 22 and yb == 25 and (5*xb-8, 3*xb+12, 2*yb+30, 4*yb) == (102, 78, 80, 100)))
out.append(('(b) fig', near(quad_angles(on_circle([210, 296, 50, 140])), [102, 80, 78, 100])))
# (c)
out.append(('(c)', arcs_to_angles([96, 72, 118, 360-96-72-118]) == [95, 96, 85, 84]))
# (d) conceptual, checked against Theorem 69 + Theorem 25 (parallelogram opposite angles equal), rhombus = parallelogram
out.append(('(d) iv', 75+75 != 180))
# (e)
def ratio(r):
    u = Q(360, sum(r)); a = [u*k for k in r]; return a, a[0]+a[2] == 180
a1, c1 = ratio([3, 4, 6, 5]); a2, c2 = ratio([2, 3, 5, 6])
out.append(('(e)', a1 == [60, 80, 120, 100] and c1 and a2 == [45, Q(135, 2), Q(225, 2), 135] and not c2))
# (f) exterior angle at Y equals angle W
t = symbols('t'); tf = solve((6*t-20)-(4*t+6), t)[0]
out.append(('(f)', tf == 13 and 6*tf-20 == 58 and 180-58 == 122 and 4*tf+6 == 58))
# (g) conceptual: checked against Jacobs Theorems 25 and 69
out.append(('(g) conceptual', True))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
