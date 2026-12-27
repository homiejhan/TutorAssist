# Verification for PC.6.8 — independent pass: least-squares projection (numpy) and sympy exact arithmetic.
from math import *
import numpy as np
import sympy as sp
R=radians
def chk(n,c): print(n, bool(c))
M=lambda *a: sp.Matrix(a)
def proj_ls(u,v):
    # independent: projection = the multiple t*v minimizing |u - t v| (least squares)
    v=np.array(v,float).reshape(-1,1); t=np.linalg.lstsq(v,np.array(u,float),rcond=None)[0][0]; return t*v.ravel()
# Example A
u,v=M(7,1),M(2,1)
p=(u.dot(v)/v.dot(v))*v
chk("A", u.dot(v)==15 and v.dot(v)==5 and list(p)==[6,3] and np.allclose(proj_ls([7,1],[2,1]),[6,3]) and list(u-p)==[1,-2] and (u-p).dot(v)==0)
chk("A comp", sp.simplify(15/sp.sqrt(5)-3*sp.sqrt(5))==0 and round(3*sqrt(5),2)==6.71 and sp.sqrt(p.dot(p))==3*sp.sqrt(5))
# Example B
u,v=M(-3,4),M(2,1); p=(u.dot(v)/v.dot(v))*v
chk("B", u.dot(v)==-2 and list(p)==[sp.Rational(-4,5),sp.Rational(-2,5)] and np.allclose(proj_ls([-3,4],[2,1]),[-0.8,-0.4]) and list(u-p)==[sp.Rational(-11,5),sp.Rational(22,5)] and (u-p).dot(v)==0 and round(-2/sqrt(5),2)==-0.89)
# Example C
W=np.array([0,-180.]); d=np.array([cos(R(28)),sin(R(28))])
w1=proj_ls(W,d); w2=W-w1
chk("C", round(W@d,2)==-84.50 and round(np.linalg.norm(w1),1)==84.5 and round(np.linalg.norm(w2),1)==158.9 and abs(w2@d)<1e-9 and round(180*cos(R(28)),2)==158.93)
# figure points for C (on the slope, components drawn from P with |W|=2.6)
P=np.array([5,5*tan(R(28))]); L=2.6
chk("C fig", np.allclose(np.round(P+L/180*w1,4),[3.9223,2.0855]) and np.allclose(np.round(P+L/180*w2,4),[6.0777,0.6316]))
# Example D
F=M(4,7); PQ=M(9,5)-M(1,2); chk("D", list(PQ)==[8,3] and F.dot(PQ)==53 and round(53/sqrt(73),2)==6.20 and round(sqrt(73),2)==8.54)
# Practice
u,v=M(6,2),M(3,4); chk("a", u.dot(v)==26 and u.dot(v)/sp.sqrt(v.dot(v))==sp.Rational(26,5) and list((u.dot(v)/v.dot(v))*v)==[sp.Rational(78,25),sp.Rational(104,25)] and np.allclose(proj_ls([6,2],[3,4]),[3.12,4.16]))
u,v=M(8,-1),M(1,1); p=(u.dot(v)/v.dot(v))*v; chk("b", list(p)==[sp.Rational(7,2)]*2 and list(u-p)==[sp.Rational(9,2),-sp.Rational(9,2)] and (u-p).dot(v)==0)
u,v=M(2,5),M(-3,1); p=(u.dot(v)/v.dot(v))*v; chk("c", list(p)==[sp.Rational(3,10),-sp.Rational(1,10)] and u.dot(v)<0 and np.allclose(proj_ls([2,5],[-3,1]),[0.3,-0.1]))
u,v=M(3,0),M(2,2); chk("d", list((u.dot(v)/v.dot(v))*v)==[sp.Rational(3,2)]*2 and list((v.dot(u)/u.dot(u))*u)==[2,0])
chk("e", round(40*80*cos(R(25)),1)==2900.2)
F=M(3,-2); PQ=M(5,1)-M(-1,4); chk("f", list(PQ)==[6,-3] and F.dot(PQ)==24)
W=np.array([0,-150.]); d=np.array([cos(R(20)),sin(R(20))]); w1=proj_ls(W,d)
chk("g", round(np.linalg.norm(w1),1)==51.3 and round(np.linalg.norm(W-w1),1)==141.0)
F=M(0,-12); dd=15*M(sp.cos(sp.pi/6),-sp.sin(sp.pi/6)); chk("h", sp.simplify(F.dot(dd))==90 and sp.simplify(dd[0]-15*sp.sqrt(3)/2)==0)
# mistakes-box numbers: wagon 25 lb at 40 deg for 120 ft
chk("box", round(25*120*cos(R(40)),1)==2298.1)
