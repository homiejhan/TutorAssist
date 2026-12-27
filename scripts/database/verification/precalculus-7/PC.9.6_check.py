# Independent check: substitute each parametrization into the rectangular equation (must simplify to 0),
# check initial/terminal points, direction (sign of the cross product of position-from-center and velocity),
# and the portion traced (sampled numerically).
from sympy import *
t, x, y = symbols('t x y', real=True)
def on(F, X, Y): return simplify(F.subs({x: X, y: Y}, simultaneous=True)) == 0
def ccw(X, Y, h, k, tv):  # orientation at t = tv: z of (P - C) x P'
    v = ((X-h)*diff(Y,t) - (Y-k)*diff(X,t)).subs(t, tv)
    return simplify(v) > 0
out = []
F = (x-3)**2/16 + (y+1)**2/9 - 1
X1, Y1 = 3 + 4*cos(t), -1 + 3*sin(t); X2, Y2 = 3 + 4*sin(t), -1 + 3*cos(t)
out.append(("A", on(F,X1,Y1) and on(F,X2,Y2) and (X1.subs(t,0),Y1.subs(t,0))==(7,-1) and ccw(X1,Y1,3,-1,1) and (X2.subs(t,0),Y2.subs(t,0))==(3,2) and not ccw(X2,Y2,3,-1,1)))
X, Y = -2 + 5*cos(t), 1 + 2*sin(t); F = (x+2)**2/25 + (y-1)**2/4 - 1
samp = [Y.subs(t, pi*i/20) for i in range(21)]
out.append(("B", on(F,X,Y) and (X.subs(t,0),Y.subs(t,0))==(3,1) and (X.subs(t,pi),Y.subs(t,pi))==(-7,1) and all(s >= 1 for s in samp) and ccw(X,Y,-2,1,1)))
X, Y = 1 + 2*sec(t), -2 + 3*tan(t); F = (x-1)**2/4 - (y+2)**2/9 - 1
r = [X.subs(t, v) for v in [-1.3, -0.5, 0, 0.7, 1.3]]; l = [X.subs(t, v) for v in [1.8, 2.5, pi, 4.0, 4.5]]
out.append(("C", on(F,X,Y) and all(v >= 3 for v in r) and all(v <= -1 for v in l) and (X.subs(t,0),Y.subs(t,0))==(3,-2) and (X.subs(t,pi),Y.subs(t,pi))==(-1,-2) and diff(Y,t).subs(t,0) > 0 and on(F, 1+2*sqrt(2), 1)))
X, Y = t, 2*(t+1)**2 - 3; X2, Y2 = -2 + t**2/8, 1 + t
out.append(("D", on(y - 2*(x+1)**2 + 3, X, Y) and on((y-1)**2 - 8*(x+2), X2, Y2) and (X2.subs(t,0),Y2.subs(t,0))==(-2,1) and (X2.subs(t,4),Y2.subs(t,4))==(0,5)))
X, Y = -1 + 3*cos(t), 4 + 5*sin(t)
out.append(("a", on((x+1)**2/9 + (y-4)**2/25 - 1, X, Y) and (X.subs(t,0),Y.subs(t,0))==(2,4) and ccw(X,Y,-1,4,1)))
X, Y = 4 + 2*cos(t), -3 + 6*sin(t)
samp = [Y.subs(t, pi + pi*i/20) for i in range(21)]
out.append(("b", on((x-4)**2/4 + (y+3)**2/36 - 1, X, Y) and (X.subs(t,pi),Y.subs(t,pi))==(2,-3) and (X.subs(t,2*pi),Y.subs(t,2*pi))==(6,-3) and (X.subs(t,3*pi/2),Y.subs(t,3*pi/2))==(4,-9) and all(s <= -3 for s in samp) and ccw(X,Y,4,-3,4)))
X, Y = 2 + 7*sin(t), -5 + 7*cos(t)
out.append(("c", on((x-2)**2 + (y+5)**2 - 49, X, Y) and (X.subs(t,0),Y.subs(t,0))==(2,2) and not ccw(X,Y,2,-5,1)))
X, Y = 3*sec(t), -1 + 4*tan(t)
out.append(("d", on(x**2/9 - (y+1)**2/16 - 1, X, Y) and all(X.subs(t,v) >= 3 for v in [-1.4,-0.3,0,0.8,1.4]) and diff(Y,t).subs(t,0) > 0))
X, Y = 5 + 2*tan(t), -2 + 4*sec(t)
out.append(("e", on((y+2)**2/16 - (x-5)**2/4 - 1, X, Y) and all(Y.subs(t,v) >= 2 for v in [-1.4,0,1.4]) and all(Y.subs(t,v) <= -6 for v in [1.7,pi,4.6])))
X, Y = 3 + t, 1 - t**2/12
out.append(("f", on((x-3)**2 + 12*(y-1), X, Y)))
X, Y = 1 + t**2, 2*t - 3
out.append(("g", on((y+3)**2 - 4*(x-1), X, Y) and (X.subs(t,0),Y.subs(t,0))==(1,-3)))
X, Y = 20*cos(pi*t/30), 10*sin(pi*t/30)
out.append(("h", on(x**2/400 + y**2/100 - 1, X, Y) and (X.subs(t,0),Y.subs(t,0))==(20,0) and (X.subs(t,60),Y.subs(t,60))==(20,0) and simplify(X.subs(t,10))==10 and simplify(Y.subs(t,10)-5*sqrt(3))==0 and ccw(X,Y,0,0,5)))
for k_, v in out: print(k_, v)
