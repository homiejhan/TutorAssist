# Verification for PC.6.7 — sympy exact dot products; angles via atan2 differences (independent of the cos formula).
from math import *
import sympy as sp
D=degrees
def chk(n,c): print(n, bool(c))
M=lambda *a: sp.Matrix(a)
def ang_atan2(u,v):
    a=abs(atan2(float(u[1]),float(u[0]))-atan2(float(v[1]),float(v[0])))
    a=D(a); return 360-a if a>180 else a
u,v,w=M(4,-3),M(-2,5),M(1,6)
chk("A", u.dot(v)==-23 and u.dot(u)==25 and u.dot(v+w)==-37 and u.dot(w)==-14)
u,v=M(2,5),M(6,-1)
chk("B", u.dot(v)==7 and round(7/sqrt(1073),4)==0.2137 and round(ang_atan2(u,v),1)==77.7 and round(D(atan(5/2)),1)==68.2 and round(D(atan(1/6)),1)==9.5)
chk("C i", M(3,-4).dot(M(8,6))==0)
chk("C ii", M(3,-9)==sp.Rational(-3,2)*M(-2,6) and M(-2,6).dot(M(3,-9))==-60 and sp.sqrt(40)*sp.sqrt(90)==60 and round(ang_atan2(M(-2,6),M(3,-9)),6)==180)
chk("C iii", M(5,1).dot(M(2,3))==13 and round(ang_atan2(M(5,1),M(2,3)),6)==45 and sp.simplify(13/(sp.sqrt(26)*sp.sqrt(13))-1/sp.sqrt(2))==0)
A,B,C=M(1,2),M(5,3),M(2,6)
chk("D", (B-A).dot(C-A)==8 and sp.Rational(8,17)==sp.Rational(17+17-18,34) and round(ang_atan2(B-A,C-A),1)==61.9 and (C-B).dot(C-B)==18)
# Practice
chk("a", M(-3,7).dot(M(5,2))==-1 and M(5,2).dot(M(5,2))==29)
u,v,w=M(2,-1),M(3,4),M(-1,2); chk("b", u.dot(v+w)==-2 and (3*u).dot(v)==6)
v,w=M(3,2),M(-4,1); chk("c", v.dot(w)==-10 and round(-10/sqrt(221),4)==-0.6727 and round(ang_atan2(v,w),1)==132.3)
p,q=M(1,sp.sqrt(3)),M(sp.sqrt(3),1); chk("d", sp.simplify(p.dot(q)-2*sp.sqrt(3))==0 and round(ang_atan2(p,q),6)==30)
chk("e", M(6,-4).dot(M(2,3))==0 and M(6,-15)==sp.Rational(-3,2)*M(-4,10) and M(7,2).dot(M(-1,5))==3 and not (M(-1,5)/(-sp.Rational(1,7))==M(7,2)))
c=sp.symbols('c'); chk("f", sp.solve(M(2*c,5).dot(M(3,-4)),c)==[sp.Rational(10,3)])
# (g): construct vectors with |u|=6,|v|=10 at 120 deg and confirm dot=-30
uu=M(6,0); vv=M(10*sp.cos(sp.rad(120)),10*sp.sin(sp.rad(120))); chk("g", sp.simplify(uu.dot(vv))==-30)
P,Q,R=M(-1,0),M(4,2),M(1,5)
aP=ang_atan2(Q-P,R-P); aQ=ang_atan2(P-Q,R-Q); aR=ang_atan2(P-R,Q-R)
chk("h", round(aP,1)==46.4 and round(aQ,1)==66.8 and round(aR,1)==66.8 and abs(aP+aQ+aR-180)<1e-9 and round(9/sqrt(522),4)==0.3939 and (Q-P).dot(R-P)==20)
