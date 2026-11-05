from sympy import *
from fractions import Fraction as Fr
t=symbols('t', real=True)
def mono(f,a,b):
    s=solveset(diff(f,t)>0,t,Interval.open(a,b)); return s
def avg(f,a,b): return (f.subs(t,b)-f.subs(t,a))/(b-a)
out=[]
# Ex A
X=t**2-4*t; Y=2*t+1
out.append([(X.subs(t,v),Y.subs(t,v)) for v in range(6)]==[(0,1),(-3,3),(-4,5),(-3,7),(0,9),(5,11)])
out.append(mono(X,0,5)==Interval.open(2,5) and mono(Y,0,5)==Interval.open(0,5))
# Ex B
out.append(avg(X,1,4)==1 and avg(Y,1,4)==2 and (Y.subs(t,4)-Y.subs(t,1))/(X.subs(t,4)-X.subs(t,1))==2)
out.append(avg(X,0,2)==-2 and avg(Y,0,2)==2 and (Y.subs(t,2)-Y.subs(t,0))/(X.subs(t,2)-X.subs(t,0))==-1)
# Ex C table
T=[0,2,4,6,8]; xs=[1,4,6,5,2]; ys=[3,2,4,7,9]
out.append(Fr(xs[2]-xs[0],4)==Fr(5,4) and Fr(ys[4]-ys[2],4)==Fr(5,4) and Fr(ys[3]-ys[1],xs[3]-xs[1])==5)
out.append([i for i in range(4) if xs[i+1]<xs[i]]==[2,3])
# Ex D
Yb=4+50*t-16*t**2
out.append(abs(float(Yb.subs(t,2.1))-38.44)<1e-9 and abs(float(Yb.subs(t,1.9))-41.24)<1e-9 and abs(float(avg(Yb,1.9,2.1))+14)<1e-9 and abs(float(avg(Yb,1.99,2.01))+14)<1e-9)
out.append(abs(-14/float(50*sqrt(3))+0.162)<5e-4 and abs(float(50*sqrt(3))-86.6)<0.005)
# Practice (a)
X=3-t**2; Y=t**2-2*t
out.append(mono(X,-2,3)==Interval.open(-2,0) and mono(Y,-2,3)==Interval.open(1,3))
# (b)
out.append(avg(X,0,2)==-2 and avg(Y,0,2)==0 and (X.subs(t,0),Y.subs(t,0),X.subs(t,2),Y.subs(t,2))==(3,0,-1,0))
out.append(avg(X,1,3)==-4 and avg(Y,1,3)==2 and (Y.subs(t,3)-Y.subs(t,1))/(X.subs(t,3)-X.subs(t,1))==Rational(-1,2) and (X.subs(t,1),Y.subs(t,1),X.subs(t,3),Y.subs(t,3))==(2,-1,-6,3))
# (c)
xs=[-2,0,3,5,6]; ys=[5,3,2,2,4]
out.append(Fr(xs[4]-xs[0],4)==2 and Fr(ys[4]-ys[1],3)==Fr(1,3) and Fr(ys[2]-ys[0],xs[2]-xs[0])==Fr(-3,5) and [i for i in range(4) if ys[i+1]<ys[i]]==[0,1])
# (d)
X=4*cos(t); Y=4*sin(t)
out.append(solveset(diff(X,t)<0,t,Interval.open(0,2*pi))==Interval.open(0,pi) and solveset(diff(Y,t)<0,t,Interval.open(0,2*pi))==Interval.open(pi/2,3*pi/2))
# (e)
X=t**3-3*t; Y=t**2+1
out.append(abs(float(X.subs(t,1.1))+1.969)<1e-9 and abs(float(X.subs(t,0.9))+1.971)<1e-9 and abs(float(avg(X,0.9,1.1))-0.01)<1e-9 and abs(float(avg(Y,0.9,1.1))-2)<1e-9)
out.append(mono(X,-1,3)==Interval.open(1,3))
# (f)
out.append(Fr(6,-3)==-2)
# (g)
X=4*t; Y=30+6*t-t**2
out.append((Y.subs(t,0),Y.subs(t,3),Y.subs(t,6))==(30,39,30) and avg(Y,0,3)==3 and avg(Y,3,6)==-3 and mono(Y,0,10)==Interval.open(0,3) and Rational(9,12)==Rational(3,4))
# (h) new: x(t) = 3 - t^2 on [-2, 2]: zero average horizontal rate, but right then left
X=3-t**2
out.append(X.subs(t,-2)==-1 and X.subs(t,2)==-1 and avg(X,-2,2)==0 and X.subs(t,0)==3)
out.append(mono(X,-2,2)==Interval.open(-2,0) and solveset(diff(X,t)<0,t,Interval.open(-2,2))==Interval.open(0,2))
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
