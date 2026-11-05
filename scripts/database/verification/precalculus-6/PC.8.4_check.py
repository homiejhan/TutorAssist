from sympy import *
import math
t=symbols('t', real=True); x,y=symbols('x y', real=True)
def on(F,X,Y): return simplify(F.subs({x:X,y:Y},simultaneous=True))==0
def pt(X,Y,v): return (simplify(X.subs(t,v)),simplify(Y.subs(t,v)))
def orient(X,Y,a,b):  # sign of cross product about center via numeric
    pass
out=[]
# Ex A
X=-2+6*t; Y=5-4*t
out.append(pt(X,Y,0)==(-2,5) and pt(X,Y,1)==(4,1) and pt(X,Y,Rational(1,2))==(1,3))
X2=4-6*t; Y2=1+4*t; out.append(pt(X2,Y2,0)==(4,1) and pt(X2,Y2,1)==(-2,5))
X3=-2+2*t; Y3=5-Rational(4,3)*t; out.append(pt(X3,Y3,0)==(-2,5) and pt(X3,Y3,3)==(4,1))
# Ex B
X=3+2*cos(t); Y=-1+2*sin(t); out.append(on((x-3)**2+(y+1)**2-4,X,Y) and pt(X,Y,0)==(5,-1))
X=3+2*sin(pi*t/2); Y=-1+2*cos(pi*t/2)
out.append(on((x-3)**2+(y+1)**2-4,X,Y) and pt(X,Y,0)==(3,1) and pt(X,Y,1)==(5,-1) and pt(X,Y,4)==(3,1) and all(pt(X,Y,v)!=(3,1) for v in [1,2,3]))
# clockwise: cross((p-c), v) <0
cx=(X-3)*diff(Y,t)-(Y+1)*diff(X,t); out.append(all(float(cx.subs(t,v))<0 for v in [0.3,1.7,3.2]))
# Ex C
out.append(on(y-(x**3-2*x),t,t**3-2*t) and on(y-(x**3-2*x),-t,-t**3+2*t) and pt(-t,-t**3+2*t,-2)==(2,4) and pt(-t,-t**3+2*t,1)==(-1,1) and 2**3-2*2==4)
out.append(on(x-(y**2-4*y),t**2-4*t,t) and pt(t**2-4*t,t,2)==(-4,2))
# Ex D
X=1+3*cos(t); Y=-2+2*sin(t); out.append(on((x-1)**2/9+(y+2)**2/4-1,X,Y) and pt(X,Y,pi/2)==(1,0) and pt(X,Y,0)==(4,-2))
# Mistake: x=t^2 for y=9-x^2 only x>=0 (trivial)
# Practice
X=1+6*t; Y=-3+3*t; out.append(pt(X,Y,0)==(1,-3) and pt(X,Y,1)==(7,0) and pt(X,Y,Rational(1,3))==(3,-2))
X=-1+t; Y=4-2*t; out.append(on(y-(-2*x+2),X,Y) and pt(X,Y,0)==(-1,4))
X=-2+5*cos(t); Y=1+5*sin(t); out.append(on((x+2)**2+(y-1)**2-25,X,Y) and pt(X,Y,0)==(3,1) and float(diff(Y,t).subs(t,0))>0)
X=3*sin(pi*t/3); Y=3*cos(pi*t/3)
cx=X*diff(Y,t)-Y*diff(X,t)
out.append(on(x**2+y**2-9,X,Y) and pt(X,Y,0)==(0,3) and pt(X,Y,6)==(0,3) and all(float(cx.subs(t,v))<0 for v in [0.5,2,5]) and pt(X,Y,1)==(3*sqrt(3)/2,Rational(3,2)))
out.append(on(y-(2-x**2),t,2-t**2) and on(y-(2-x**2),-t,2-t**2) and pt(-t,2-t**2,-3)==(3,-7) and pt(-t,2-t**2,1)==(-1,1))
out.append(on(x-(y**2+2*y),t**2+2*t,t))
out.append(on(x**2/16+(y-3)**2/25-1,4*cos(t),3+5*sin(t)))
X=20*sin(pi*t/2); Y=22-20*cos(pi*t/2)
out.append(simplify(X-20*cos(pi*t/2-pi/2))==0 and simplify(Y-(22+20*sin(pi*t/2-pi/2)))==0)
out.append(on(x**2+(y-22)**2-400,X,Y) and pt(X,Y,0)==(0,2) and pt(X,Y,1)==(20,22))
cx=X*diff(Y,t)-(Y-22)*diff(X,t); out.append(all(float(cx.subs(t,v))>0 for v in [0.3,1.5,3.5]))
xv,yv=pt(X,Y,Rational(3,2)); out.append(abs(float(xv)-14.14)<0.005 and abs(float(yv)-36.14)<0.005)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
