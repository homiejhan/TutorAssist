# Independent check: substitute the rotation formulas with sympy and compare with the stated
# standard forms; discriminants computed directly; vertices converted back and substituted.
from sympy import *
x, y, X, Y, k = symbols('x y X Y k', real=True)
def rot(F, th_cos, th_sin):
    G = expand(F.subs({x: X*th_cos - Y*th_sin, y: X*th_sin + Y*th_cos}, simultaneous=True))
    return simplify(G)
def theta(A, B, C):
    # independent: solve B cos2t + (C-A) sin2t = 0 for acute t numerically
    t = symbols('t')
    return nsolve(B*cos(2*t) + (C-A)*sin(2*t), t, 0.6 if (A-C)/B > 0 else 1.0 if (A-C)/B < 0 else 0.785)
def same(G, H):  # G proportional to H
    r = simplify(G/H); return r.is_number and r != 0
out = []
# A
F = x**2 + 6*x*y + y**2 - 8
G = rot(F, sqrt(2)/2, sqrt(2)/2)
out.append(("A", abs(theta(1,6,1) - pi/4) < 1e-9 and same(G, X**2/2 - Y**2/4 - 1) and F.subs({x:1,y:1})==0 and F.subs({x:-1,y:-1})==0))
# B
F = 3*x**2 - 4*sqrt(3)*x*y + 7*y**2 - 9
G = rot(F, sqrt(3)/2, Rational(1,2))
out.append(("B", abs(theta(3,-4*sqrt(3),7) - pi/6) < 1e-9 and same(G, X**2/9 + Y**2 - 1) and simplify(F.subs({x:3*sqrt(3)/2, y:Rational(3,2)}))==0))
# C
F = 5*x**2 + 4*x*y + 2*y**2 - 6
G = rot(F, 2/sqrt(5), 1/sqrt(5))
out.append(("C", abs(theta(5,4,2) - asin(1/sqrt(5))) < 1e-9 and same(G, X**2 + Y**2/6 - 1) and abs(float(asin(1/sqrt(5))*180/pi) - 26.6) < 0.05))
# D
disc = lambda A,B,C: B**2 - 4*A*C
Ap = Rational(4,2) + Rational(-3,2); Cp = Rational(4,2) - Rational(-3,2)
G = rot(2*x**2 - 3*x*y + 2*y**2, sqrt(2)/2, sqrt(2)/2)
out.append(("D", disc(2,-3,2)==-7 and disc(1,-4,4)==0 and disc(0,3,-1)==9 and simplify(G - (Ap*X**2 + Cp*Y**2))==0 and -4*Ap*Cp==-7))
# a
t2 = theta(8,12,3)
out.append(("a", abs(theta(3,8,3)-pi/4)<1e-9 and abs(theta(1,2*sqrt(3),3)-pi/3)<1e-9 and abs(sin(t2)-2/sqrt(13))<1e-9 and abs(cos(t2)-3/sqrt(13))<1e-9 and abs(float(t2*180/pi)-33.7)<0.05))
out.append(("b", disc(2,-5,2)==9 and disc(4,4,1)==0 and disc(3,2,5)==-56))
F = x*y + 8; G = rot(F, sqrt(2)/2, sqrt(2)/2)
v = [(simplify(sqrt(2)/2*(0 - s)), simplify(sqrt(2)/2*(0 + s))) for s in (4, -4)]
out.append(("c", same(G, Y**2/16 - X**2/16 - 1) and set(v)=={(-2*sqrt(2), 2*sqrt(2)), (2*sqrt(2), -2*sqrt(2))} and all(F.subs({x:p[0],y:p[1]})==0 for p in v)))
F = 3*x**2 + 10*x*y + 3*y**2 + 16; G = rot(F, sqrt(2)/2, sqrt(2)/2)
out.append(("d", same(G, Y**2/8 - X**2/2 - 1)))
F = x**2 - 2*sqrt(3)*x*y - y**2 + 4; G = rot(F, Rational(1,2), sqrt(3)/2)
out.append(("e", abs(theta(1,-2*sqrt(3),-1)-pi/3)<1e-9 and same(G, X**2/2 - Y**2/2 - 1) and simplify(4*G - (-8*X**2 + 8*Y**2 + 16))==0))
F = 5*x**2 - 12*x*y + 10*y**2 - 14; G = rot(F, 3/sqrt(13), 2/sqrt(13)); t6 = theta(5,-12,10)
out.append(("f", abs(sin(t6)-2/sqrt(13))<1e-9 and same(G, X**2/14 + Y**2 - 1) and simplify(13*G - (13*X**2 + 182*Y**2 - 182))==0))
F = x**2 + 2*x*y + y**2 + sqrt(2)*x - sqrt(2)*y; G = rot(F, sqrt(2)/2, sqrt(2)/2)
out.append(("g", same(G, Y - X**2) and disc(1,2,1)==0))
d = k**2 - 144
lines = expand((2*x+3*y-6)*(2*x+3*y+6)) - expand(4*x**2 + 12*x*y + 9*y**2 - 36)
out.append(("h", d.subs(k,0) < 0 and d.subs(k,11.9) < 0 and d.subs(k,12.1) > 0 and d.subs(k,-13) > 0 and d.subs(k,12)==0 and lines==0))
for k_, v_ in out: print(k_, v_)
