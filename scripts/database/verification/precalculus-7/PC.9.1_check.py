# Independent check: horizontal points solve F=0, F_x=0; vertical points solve F=0, F_y=0 (implicit derivative)
from sympy import *
x, y = symbols('x y', real=True)
def hv(F):
    H = solve([F, diff(F, x)], [x, y], dict=True)
    V = solve([F, diff(F, y)], [x, y], dict=True)
    H = {(s[x], s[y]) for s in H}; V = {(s[x], s[y]) for s in V}
    return H, V
def pieces_ok(F, ys):
    return all(simplify(F.subs(y, e)) == 0 for e in ys)
out = []
# Example A
F = x**2 + y**2 - 25
H, V = hv(F); out.append(("A", H == {(0,5),(0,-5)} and V == {(5,0),(-5,0)} and pieces_ok(F,[sqrt(25-x**2),-sqrt(25-x**2)])))
# Example B
F = 9*x**2 + 4*y**2 - 36
H, V = hv(F); out.append(("B", H == {(0,3),(0,-3)} and V == {(2,0),(-2,0)} and pieces_ok(F,[Rational(3,2)*sqrt(4-x**2)])))
# Example C
F = x**2 + x*y + y**2 - 3
H, V = hv(F); out.append(("C", H == {(-1,2),(1,-2)} and V == {(2,-1),(-2,1)} and pieces_ok(F,[(-x+sqrt(12-3*x**2))/2,(-x-sqrt(12-3*x**2))/2])))
# Example D: xy=4, no horizontal/vertical points, decreasing
F = x*y - 4
H, V = hv(F); out.append(("D", H == set() and V == set() and diff(4/x, x).subs(x, 1) < 0))
# (a)
out.append(("a", solve(3*x+4*y-12, y) == [(12-3*x)/4] and len(solve((x+y**2-9).subs(x,5), y)) == 2 and len(solve(x**2*y-8, y)) == 1))
# (b)
F = x**2 + 4*y**2 - 16
H, V = hv(F); out.append(("b", H == {(0,2),(0,-2)} and V == {(4,0),(-4,0)} and pieces_ok(F,[sqrt(16-x**2)/2])))
# (c)
F = (x-1)**2 + (y+2)**2 - 9
H, V = hv(F); out.append(("c", H == {(1,1),(1,-5)} and V == {(-2,-2),(4,-2)} and pieces_ok(F,[-2+sqrt(9-(x-1)**2)])))
# (d)
F = y**2 - x**2 - 4
H, V = hv(F); top = sqrt(x**2+4)
out.append(("d", H == {(0,2),(0,-2)} and V == set() and pieces_ok(F,[top]) and diff(top,x).subs(x,-1) < 0 and diff(top,x).subs(x,1) > 0))
# (e)
F = x*y + 6
H, V = hv(F); out.append(("e", H == set() and V == set() and diff(-6/x, x).subs(x, 1) > 0 and diff(-6/x, x).subs(x, -1) > 0))
# (f)
F = x**2 - x*y + y**2 - 12
H, V = hv(F); out.append(("f", H == {(2,4),(-2,-4)} and V == {(4,2),(-4,-2)} and pieces_ok(F,[(x+sqrt(48-3*x**2))/2,(x-sqrt(48-3*x**2))/2])))
# (g)
F = x**2 + x*y + y**2 - 7
ys = solve(F.subs(x,-1), y); plus = ((-x + sqrt(28-3*x**2))/2).subs(x,-1)
out.append(("g", F.subs({x:-1,y:3}) == 0 and set(ys) == {3,-2} and plus == 3))
# (h)
F = x**2/400 + y**2/100 - 1
H, V = hv(F)
# counterclockwise param x=20cos t, y=10 sin t ; y' = 10cos t > 0 in Q1 (0<t<pi/2) and Q4 (3pi/2<t<2pi)
t = symbols('t')
yp = diff(10*sin(t), t)
out.append(("h", H == {(0,10),(0,-10)} and V == {(20,0),(-20,0)} and yp.subs(t, pi/4) > 0 and yp.subs(t, 7*pi/4) > 0 and yp.subs(t, 3*pi/4) < 0 and yp.subs(t, 5*pi/4) < 0))
for k, v in out: print(k, v)
