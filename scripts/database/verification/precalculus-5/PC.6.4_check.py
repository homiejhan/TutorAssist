# Verification for PC.6.4 — independent pass with coordinates (numpy), not the Law of Cosines.
from math import *
import numpy as np
R=radians; D=degrees
def chk(n,c): print(n, bool(c))
def vec(mag,ang): return np.array([mag*cos(R(ang)), mag*sin(R(ang))])
def angle(u,v): return D(acos(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v))))
nrm=np.linalg.norm
# Example A
u=np.array([-1,5])-np.array([-4,1]); v=np.array([4,1])-np.array([1,-3])
chk("A", nrm(u)==5 and nrm(v)==5 and (u==v).all() and u[1]/u[0]==4/3 and (np.array([1,-3])-np.array([-4,1])==np.array([5,-4])).all())
# Example B
u=np.array([4,1]); v=np.array([1,3]); chk("B", ((u+v)==np.array([5,4])).all() and ((v+u)==(u+v)).all())
# Example C
a=vec(7,0); b=vec(11,48)
chk("C sum", round(nrm(a+b)**2,2)==273.05 and round(nrm(a+b),2)==16.52)
chk("C dir", round(angle(a,a+b),1)==29.7 and round(11*sin(R(132))/nrm(a+b),4)==0.4947 and round((49+nrm(a+b)**2-121)/(2*7*nrm(a+b)),4)==0.8691)
chk("C diff", round(nrm(a-b)**2,2)==66.95 and round(nrm(a-b),2)==8.18)
# Example D
u=vec(3,10); v=vec(4,70)
chk("D", abs(nrm(2*u-v)-2*sqrt(7))<1e-12 and round(nrm(2*u-v),2)==5.29 and abs(nrm(2*u-v)**2-28)<1e-9)
# Practice (a)
P={'A':(-5,2),'B':(-2,4),'C':(1,1),'D':(4,3),'E':(-4,-1),'F':(-1,-3),'G':(5,-1),'H':(-1,-5)}
V=lambda p,q: np.array(P[q])-np.array(P[p])
u,vv,w,z=V('A','B'),V('C','D'),V('E','F'),V('G','H')
chk("a", (vv==u).all() and (z==-2*u).all() and abs(nrm(w)-nrm(u))<1e-12 and not (w==u).all() and abs(nrm(u)-sqrt(13))<1e-12)
# (b) parallelogram O A C B with OA=a, OB=b, C=a+b (symbolic check with random vectors)
a=np.array([3.,1.]); b=np.array([1.,2.]); O=np.zeros(2); A=a; B=b; C=a+b
chk("b", np.allclose(C-O,a+b) and np.allclose(A-B,a-b) and np.allclose(B-A,b-a) and np.allclose(B-C,-a))
u=vec(6,0); v=vec(8,90); chk("c", round(nrm(u+v),6)==10 and round(angle(u,u+v),1)==53.1)
a=vec(12,0); b=vec(5,70)
chk("d", round(nrm(a+b)**2,2)==210.04 and round(nrm(a+b),2)==14.49 and round(angle(a,a+b),1)==18.9 and round(5*sin(R(110))/nrm(a+b),4)==0.3242)
chk("e", round(nrm(a-b)**2,2)==127.96 and round(nrm(a-b),2)==11.31)
u=vec(4,0); v=vec(4,120); chk("f", abs(nrm(u+v)-4)<1e-12)
v=vec(2.5,33); w=-0.4*v; chk("g", abs(nrm(w)-1.0)<1e-12 and abs(np.dot(v,w)/(nrm(v)*nrm(w))+1)<1e-12)  # cos(angle) = -1: opposite direction
d1=vec(3,0); d2=vec(2,75); t=d1+d2
chk("h", round(nrm(t)**2,2)==16.11 and round(nrm(t),2)==4.01 and round(angle(d1,t),1)==28.8 and round(2*sin(R(105))/nrm(t),4)==0.4814)
