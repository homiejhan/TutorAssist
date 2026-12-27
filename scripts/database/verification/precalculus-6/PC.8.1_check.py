from sympy import *
import numpy as np
t=symbols('t', real=True); x,y=symbols('x y', real=True)
def sat(F, X, Y, ts):  # rectangular F(x,y)=0 holds along the curve
    return all(abs(float(F.subs({x:X.subs(t,v), y:Y.subs(t,v)})))<1e-9 for v in ts)
def rng(X, a, b):
    f=lambdify(t,X,'numpy'); v=f(np.linspace(a,b,20001)); return v.min(), v.max()
out=[]
# Ex A
X=2-t; Y=t**2-2*t
out.append([(X.subs(t,v),Y.subs(t,v)) for v in [-1,0,1,2,3]]==[(3,3),(2,0),(1,-1),(0,0),(-1,3)])
out.append(sat(y-(x**2-2*x),X,Y,[-1,-0.3,0.5,1.7,3]) and expand((2-x)**2-2*(2-x))==x**2-2*x)
lo,hi=rng(X,-1,3); out.append(abs(lo+1)<1e-9 and abs(hi-3)<1e-9)
# Ex B
X=sqrt(t-1); Y=3-t
out.append(sat(y-(2-x**2),X,Y,[1,1.5,3,5,7]) and (X.subs(t,5),Y.subs(t,5))==(2,-2) and (X.subs(t,1),Y.subs(t,1))==(0,2))
# Ex C
X=4*sin(t); Y=3*cos(t)
out.append(sat(x**2/16+y**2/9-1,X,Y,[0,0.4,1.2,2.5,3.1]))
out.append([(X.subs(t,v),Y.subs(t,v)) for v in [0,pi/2,pi]]==[(0,3),(4,0),(0,-3)])
lo,hi=rng(X,0,np.pi); out.append(lo>-1e-9)
# clockwise: cross product of (pos, velocity) negative
vx=diff(X,t); vy=diff(Y,t); out.append(all(float((X*vy-Y*vx).subs(t,v))<0 for v in [0.3,1.5,2.8]))
# Ex D
X=sec(t); Y=2*tan(t)
out.append(sat(x**2-y**2/4-1,X,Y,[-1.2,-0.5,0,0.7,1.3]) and rng(X,-1.5,1.5)[0]>=1-1e-12)
out.append(simplify(X.subs(t,pi/4)-sqrt(2))==0 and Y.subs(t,pi/4)==2 and 2-Rational(4,4)==1)
out.append(all(float(diff(Y,t).subs(t,v))>0 for v in [-1.2,0,1.2]))
# Practice (a)
X=t+2; Y=1-t**2
out.append([(X.subs(t,v),Y.subs(t,v)) for v in [-2,-1,0,1,2]]==[(0,-3),(1,0),(2,1),(3,0),(4,-3)])
out.append(sat(y-(1-(x-2)**2),X,Y,[-2,-0.5,1,2]))
# (b)
X=3*t-1; Y=2*t+5; out.append(sat(y-(Rational(2,3)*x+Rational(17,3)),X,Y,[-3,0,2.5]))
# (c)
X=sqrt(t+3); Y=t-1; out.append(sat(y-(x**2-4),X,Y,[-3,-1,2,6]) and (X.subs(t,-3),Y.subs(t,-3))==(0,-4))
# (d)
X=2*cos(t); Y=2*sin(t); out.append(sat(x**2+y**2-4,X,Y,[2,3,4]) and rng(X,np.pi/2,3*np.pi/2)[1]<1e-9)
out.append([(X.subs(t,v),Y.subs(t,v)) for v in [pi/2,pi,3*pi/2]]==[(0,2),(-2,0),(0,-2)])
# (e)
X=2*sin(t); Y=5*cos(t); out.append(sat(x**2/4+y**2/25-1,X,Y,[0,1,2,4,6]) and (X.subs(t,0),Y.subs(t,0))==(0,5) and (X.subs(t,pi/2),Y.subs(t,pi/2))==(2,0))
vx=diff(X,t); vy=diff(Y,t); out.append(all(float((X*vy-Y*vx).subs(t,v))<0 for v in [0.3,1.5,2.8,4,5.5]))
# (f)
X=2*sec(t); Y=3*tan(t); out.append(sat(x**2/4-y**2/9-1,X,Y,[-1.2,0,1.2]) and rng(X,-1.5,1.5)[0]>=2-1e-12)
# (g)
X=t**2; Y=2*t+1; out.append(sat(x-(y-1)**2/4,X,Y,[-3,-1,0,2]))
# (h)
out.append(sat(y-x**2,t**2,t**4,[-2,-1,0,1,2]) and rng(t**2,-5,5)[0]>=0)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
