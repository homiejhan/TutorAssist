from sympy import *
import numpy as np
t=symbols('theta', real=True)
def behavior(f, a, b):
    """'away' or 'toward' from sign of r and monotonicity sampled on (a,b)"""
    fn=lambdify(t,f,'numpy'); th=np.linspace(float(a),float(b),2001)[1:-1]; rv=fn(th)
    sgn=np.sign(rv); d=np.sign(np.diff(rv))
    if not (np.all(sgn==sgn[0])): return 'mixed'
    if not np.all(d==d[0]): return 'mixed-mono'
    absr=np.abs(rv); return 'away' if absr[-1]>absr[0] else 'toward'
out=[]
# Example A
f=4*cos(2*t)
out.append([behavior(f,a,b) for a,b in [(0,pi/4),(pi/4,pi/2),(pi/2,3*pi/4),(3*pi/4,pi)]]==['toward','away','toward','away'])
out.append(f.subs(t,pi/2)==-4)
# Example B
f=2+3*sin(t)
a1=(f.subs(t,pi/6)-f.subs(t,0))/(pi/6); a2=(f.subs(t,pi/2)-f.subs(t,pi/6))/(pi/3)
out.append(simplify(a1-9/pi)==0 and abs(float(a1)-2.865)<5e-4)
out.append(simplify(a2-Rational(9,2)/pi)==0 and abs(float(a2)-1.432)<5e-4)
out.append(simplify(a1-2*a2)==0)
# Example C
f=1-3*sin(t)
out.append(behavior(f,0,0.34)=='toward' and behavior(f,0.3398,pi/2)=='away')
fn=lambdify(t,f); th=np.linspace(0,2*np.pi,400001); rv=fn(th)
out.append(abs(rv.min()+2)<1e-9 and abs(th[rv.argmin()]-np.pi/2)<1e-4 and abs(rv.max()-4)<1e-9 and abs(th[rv.argmax()]-3*np.pi/2)<1e-4)
z=float(asin(Rational(1,3))); out.append(abs(z-0.340)<5e-4 and abs(np.pi-z-2.802)<5e-4)
out.append(abs(np.sin(0.340)-0.3335)<5e-4 and abs(1-3*np.sin(0.340))<0.005)
# farthest points rectangular
out.append(simplify(4*cos(3*pi/2))==0 and simplify(4*sin(3*pi/2))==-4 and simplify(-2*sin(pi/2))==-2)
# Example D
f=4*sin(2*t); c=pi/3
rp=float(f.subs(t,c+0.1)); rm=float(f.subs(t,c-0.1))
out.append(abs(rp-2.9977)<5e-5 and abs(rm-3.7924)<5e-5 and abs((rp-rm)/0.2+3.97)<0.005)
out.append(f.subs(t,c)==2*sqrt(3))
e2=(float(f.subs(t,c+0.01))-float(f.subs(t,c-0.01)))/0.02; out.append(abs(e2+4.00)<0.005)
# mistakes: 30 vs pi/6 factor ~57
out.append(abs(30/(np.pi/6)-57.3)<0.1)
# Practice
f=3*sin(2*t)
out.append([behavior(f,a,b) for a,b in [(0,pi/4),(pi/4,pi/2),(pi/2,3*pi/4),(3*pi/4,pi)]]==['away','toward','away','toward'])
# (b) conceptual: r>0 decreasing on [0,pi/2] -> toward; r<0 decreasing on [pi/2,pi] -> away; farthest |f(pi)|=3; (-3,pi)->(3,0)
out.append((-3*cos(pi), -3*sin(pi))==(3,0) and 3>2)
f=4+2*cos(t); a=(f.subs(t,pi/3)-f.subs(t,0))/(pi/3); out.append(simplify(a+3/pi)==0 and abs(float(a)+0.955)<5e-4)
th1,th2=symbols('a b'); out.append(simplify((3*th2-3*th1)/(th2-th1))==3 and abs(float(6*pi)-18.850)<5e-4)
f=2-3*cos(t); fn=lambdify(t,f); rv=fn(th)
out.append(behavior(f,0,pi) in ('away','toward','mixed') )  # monotonic check below
d=np.diff(rv); out.append(np.all(d[th[:-1]<np.pi-1e-6]>=-1e-12) and np.all(d[th[:-1]>np.pi+1e-6]<=1e-12))
out.append(abs(rv.max()-5)<1e-9 and abs(rv.min()+1)<1e-9 and simplify(5*cos(pi))==-5 and simplify(-1*cos(0))==-1)
z=float(acos(Rational(2,3))); out.append(abs(z-0.841)<5e-4 and abs(2*np.pi-z-5.442)<5e-4)
f=2+4*sin(t); c=pi/6
rp=float(f.subs(t,c+0.05)); rm=float(f.subs(t,c-0.05))
out.append(abs(rp-4.17063)<5e-6 and abs(rm-3.82437)<5e-6 and abs((rp-rm)/0.1-3.463)<5e-4 and f.subs(t,c)==4)
out.append(abs(float(c+0.05)-0.5736)<5e-5 and abs(float(c-0.05)-0.4736)<5e-5)
f=10+4*cos(2*t); a=(f.subs(t,pi/4)-f.subs(t,0))/(pi/4); out.append(simplify(a+16/pi)==0 and abs(float(a)+5.093)<5e-4)
out.append(solveset(diff(f,t)>0,t,Interval.open(0,pi))==Interval.open(pi/2,pi))
out.append(maximum(f,t,Interval(0,pi))==14 and f.subs(t,0)==14 and f.subs(t,pi)==14)
# (h) new: r = 1 + 2cos(theta) on its inner loop (2pi/3, 4pi/3)
f=1+2*cos(t)
out.append(f.subs(t,2*pi/3)==0 and f.subs(t,4*pi/3)==0 and float(f.subs(t,pi*0.9))<0 and float(f.subs(t,pi*1.1))<0)
out.append(behavior(f,2*pi/3,pi)=='away' and behavior(f,pi,4*pi/3)=='toward')
_fn=lambdify(t,f,'numpy'); _th=np.linspace(2*np.pi/3,4*np.pi/3,20001); _rv=_fn(_th)
out.append(abs(_th[np.argmax(np.abs(_rv))]-np.pi)<1e-3 and abs(_rv.min()+1)<1e-9 and f.subs(t,pi)==-1)
out.append(simplify(f.subs(t,pi)*cos(pi))==1 and simplify(f.subs(t,pi)*sin(pi))==0)  # (-1, pi) is the point (1, 0)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
