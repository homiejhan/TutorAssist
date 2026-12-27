from sympy import *
import numpy as np
t=symbols('theta', real=True); r=symbols('r', real=True)
def eqv(F1,F2):  # F(r,theta)=0 forms equivalent (up to sign) for all theta,r
    return simplify(expand_trig(F1-F2))==0 or simplify(expand_trig(F1+F2))==0
def tests(F):  # F(r,t)=0
    pa = eqv(F, F.subs(t,-t))
    yb = eqv(F, F.subs({r:-r, t:-t}, simultaneous=True))
    ys = eqv(F, F.subs(t, pi-t))
    po = eqv(F, F.subs(r,-r))
    return pa,yb,ys,po
def petals(f, T):  # count distinct tip directions where |r| is max (clustered)
    th=np.linspace(0,T,200001); rv=f(th); m=np.abs(rv).max()
    idx=np.where(np.abs(np.abs(rv)-m)<1e-6)[0]
    dirs=[]
    for i in idx:
        d=(th[i]+(np.pi if rv[i]<0 else 0))%(2*np.pi)
        if not any(min(abs(d-e),2*np.pi-abs(d-e))<0.01 for e in dirs): dirs.append(d)
    return len(dirs), sorted(dirs)
out=[]
# Example A
F=r-(3-3*sin(t)); out.append(tests(F)==(False,False,True,False))
vals=[(3-3*sin(v)).evalf() for v in [-pi/2,-pi/3,-pi/6,0,pi/6,pi/3,pi/2]]
out.append([round(float(v),2) for v in vals]==[6,5.6,4.5,3,1.5,0.4,0])
x5=float(1.5*cos(5*pi/6)); out.append(abs(x5+1.30)<0.005 and float(3-3*sin(5*pi/6))==1.5)
# Example B
f=2-4*cos(t)
out.append(set(solveset(f,t,Interval(0,2*pi)))=={pi/3,5*pi/3})
out.append(f.subs(t,0)==-2 and f.subs(t,pi)==6 and f.subs(t,pi/2)==2)
out.append(tests(r-f)[0])
out.append(all(float(f.subs(t,v))<0 for v in [0.1,0.5,1.0,5.3,6.0]) and all(float(f.subs(t,v))>0 for v in [1.1,2,3,4,5.2]))
# Example C
f=5*sin(3*t); out.append(tests(r-f)[1])
n,d=petals(lambda th:5*np.sin(3*th), np.pi); out.append(n==3 and all(any(abs(a-b)<2e-3 for a in d) for b in [np.pi/6,5*np.pi/6,3*np.pi/2]))
out.append(f.subs(t,pi/2)==-5)
out.append(set(solveset(f,t,Interval(0,pi)))=={0,pi/3,2*pi/3,pi})
out.append(abs(5*np.cos(np.pi/6)-4.33)<0.005)
# Example D
F=r**2-9*cos(2*t); out.append(tests(F)[0] and tests(F)[1] and tests(F)[3])
vals=[3*sqrt(cos(2*v)) for v in [0,pi/12,pi/8,pi/6,pi/4]]
out.append([round(float(v),2) for v in vals]==[3,2.79,2.52,2.12,0])
# Gallery shape claims: r=1+2sin -> inner loop (a/b<1), 2+1.5sin -> dimpled 1<4/3<2
out.append(Rational(1,2)<1 and 1<Rational(4,3)<2)
# Practice (a)
out.append(tests(r-(5-2*cos(t)))==(True,False,False,False))
F=r**2-16*sin(2*t); res=tests(F); out.append(res[0]==False and res[1]==False and res[3]==True)
# (b)
ratios=[Rational(4,4),Rational(3,5),Rational(5,3),Rational(7,2)]  # (ii) is now r = 3 + 5cos(theta)
out.append(ratios[0]==1 and ratios[1]<1 and 1<ratios[2]<2 and ratios[3]>=2)
_rv=3+5*np.cos(np.linspace(0,2*np.pi,20001)); out.append(_rv.min()<0<_rv.max())  # (ii) r changes sign: an inner loop
n,_=petals(lambda th:3*np.cos(4*th),2*np.pi); out.append(n==8)
n,_=petals(lambda th:6*np.sin(5*th),2*np.pi); out.append(n==5)
x,y=symbols('x y'); out.append(simplify(((-6*cos(t))*cos(t)+3)**2+((-6*cos(t))*sin(t))**2-9)==0)
# (c)
vals=[3+2*cos(v) for v in [0,pi/6,pi/3,pi/2,2*pi/3,5*pi/6,pi]]
out.append([simplify(v) for v in vals]==[5,3+sqrt(3),4,3,2,3-sqrt(3),1] and abs(float(3+sqrt(3))-4.73)<0.005 and abs(float(3-sqrt(3))-1.27)<0.005)
out.append(1<Rational(3,2)<2 and tests(r-(3+2*cos(t)))[0])
# (d)
n,d=petals(lambda th:2*np.sin(4*th),2*np.pi); out.append(n==8)
sol=solveset(2*sin(4*t)-2,t,Interval.Ropen(0,2*pi)); out.append(set(sol)=={pi/8,5*pi/8,9*pi/8,13*pi/8})
sol2=solveset(2*sin(4*t)+2,t,Interval.Ropen(0,2*pi)); out.append(set(sol2)=={3*pi/8,7*pi/8,11*pi/8,15*pi/8})
# (e)
th=np.linspace(0,2*np.pi,100001); ok=np.sin(2*th)>=0
xs=np.sqrt(np.clip(16*np.sin(2*th),0,None))*np.cos(th); ys=np.sqrt(np.clip(16*np.sin(2*th),0,None))*np.sin(th)
quads=set()
for a,b,o in zip(xs,ys,ok):
    if o and abs(a)>1e-6 and abs(b)>1e-6: quads.add((a>0,b>0))
out.append(quads=={(True,True),(False,False)})  # with r>=0 branch; r<0 branch maps QI<->QIII too
out.append(set(solveset(sin(2*t)-1,t,Interval.Ropen(0,2*pi)))=={pi/4,5*pi/4} and sqrt(16)==4)
# (f)
pts=[(simplify(v*cos(v)),simplify(v*sin(v))) for v in [pi/2,pi,2*pi,4*pi]]
out.append(pts==[(0,pi/2),(-pi,0),(2*pi,0),(4*pi,0)] and abs(float(2*pi)-6.28)<0.005)
# (g)
f=2+4*sin(t)
out.append(solveset(f<0,t,Interval(0,2*pi))==Interval.open(7*pi/6,11*pi/6))
out.append(maximum(f,t,Interval(0,2*pi))==6 and minimum(f,t,Interval(0,2*pi))==-2 and f.subs(t,pi/2)==6)
out.append(Rational(2,4)<1)
# (h)
f=3+3*cos(t)
out.append(maximum(f,t,Interval(0,2*pi))==6 and f.subs(t,0)==6 and f.subs(t,pi)==0 and f.subs(t,pi/2)==3)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
