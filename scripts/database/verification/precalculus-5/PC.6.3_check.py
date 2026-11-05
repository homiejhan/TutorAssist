# Verification for PC.6.3 — independent pass: place every point by east/north coordinates
# from its bearings and distances, then measure distances and bearings directly.
from math import *
R=radians; D=degrees
def chk(n,c): print(n, bool(c))
def vec(brg,d): return (d*sin(R(brg)), d*cos(R(brg)))
def add(*v): return (sum(a[0] for a in v), sum(a[1] for a in v))
def sub(p,q): return (p[0]-q[0], p[1]-q[1])
def brg(v): return D(atan2(v[0],v[1]))%360
def comp_to_true(ns,th,ew):
    # independent: build the direction vector from the letters, then measure its bearing
    x=(1 if ew=='E' else -1)*sin(R(th)); y=(1 if ns=='N' else -1)*cos(R(th))
    return round(brg((x,y)),6)
def true_to_comp(t):
    x,y=vec(t,1); ns='N' if y>0 else 'S'; ew='E' if x>0 else 'W'
    th=D(acos(abs(y))); return (ns,round(th,6),ew)
r1=lambda x: round(x,1)
# Example A
chk("A i", [comp_to_true('N',22,'W'),comp_to_true('S',47,'E'),comp_to_true('S',81,'W')]==[338,133,261])
chk("A ii", comp_to_true('S',62,'E')==118 and true_to_comp((118+180)%360)==('N',62,'W'))
# Example B
A=(0,0); B=vec(52,30); C=add(B,vec(comp_to_true('S',70,'E'),45))
AC=hypot(*C)
chk("B dist", r1(AC)==66.0 and round(AC**2,1)==4355.8)
ang=lambda P,Q,S: D(acos(((P[0]-Q[0])*(S[0]-Q[0])+(P[1]-Q[1])*(S[1]-Q[1]))/(hypot(*sub(P,Q))*hypot(*sub(S,Q)))))
chk("B angle B", r1(ang(A,B,C))==122.0)
chk("B angle A", r1(ang(B,A,C))==35.3 and round(45*sin(R(122))/AC,4)==0.5782)
chk("B bearing", r1(brg(C))==87.3)
chk("B check comps", round(C[0],2)==65.93 and round(C[1],2)==3.08)
# Example C: B 12 km east of A
A=(0,0); B=(12,0)
# intersect ray from A at bearing 38 with ray from B at bearing 313
d1=vec(38,1); d2=vec(313,1)
# A + t d1 = B + u d2
det=d1[0]*(-d2[1])-(-d2[0])*d1[1]
t=((B[0])*(-d2[1])-(-d2[0])*(B[1]))/det
F=(t*d1[0],t*d1[1])
chk("C AF", r1(hypot(*F))==8.2 and r1(hypot(*sub(F,B)))==9.5)
chk("C angles", r1(ang(B,A,F))==52.0 and r1(ang(A,B,F))==43.0 and r1(ang(A,F,B))==85.0)
chk("C height", round(F[1],2)==6.47)
# Example D: ship north from P(0,0); Q=(0,8)
P=(0,0); Q=(0,8); d1=vec(25,1); d2=vec(58,1)
# P + t d1 = Q + u d2
det=d1[0]*(-d2[1])+d2[0]*d1[1]
t=((Q[0])*(-d2[1])+d2[0]*(Q[1]))/det
L=(t*d1[0],t*d1[1])
chk("D QL", round(hypot(*sub(L,Q)),2)==6.21)
chk("D closest", round(L[0],2)==5.26 and r1(L[0])==5.3)
chk("D PL", round(hypot(*L),2)==12.46 and r1(ang(P,L,Q))==33.0 and r1(ang(P,Q,L))==122.0)
# Practice
chk("a", [comp_to_true('N',15,'W'),comp_to_true('S',73,'E'),comp_to_true('S',9,'W')]==[345,107,189])
chk("b", [true_to_comp(64),true_to_comp(205),true_to_comp(300)]==[('N',64,'E'),('S',25,'W'),('N',60,'W')])
chk("c", true_to_comp((comp_to_true('S',34,'W')+180)%360)==('N',34,'E') and comp_to_true('S',34,'W')==214)
H=add(vec(40,5),vec(comp_to_true('S',50,'E'),3))
chk("d", r1(hypot(*H))==5.8 and abs(hypot(*H)-sqrt(34))<1e-9 and r1(brg(H))==71.0 and r1(D(atan(3/5)))==31.0)
S1=vec(50,36); S2=vec(165,48)
chk("e", r1(hypot(*sub(S1,S2)))==71.1 and round(36**2+48**2-2*36*48*cos(R(115)),1)==5060.6)
# f: B 9 mi north of A
A=(0,0); B=(0,9); d1=vec(62,1); d2=vec(comp_to_true('S',41,'E'),1)
det=d1[0]*(-d2[1])+d2[0]*d1[1]; t=((B[0])*(-d2[1])+d2[0]*(B[1]))/det; F=(t*d1[0],t*d1[1])
chk("f", r1(hypot(*F))==6.1 and r1(hypot(*sub(F,B)))==8.2 and r1(ang(A,F,B))==77.0)
G1=vec(70,150); G=add(G1,vec(140,210))
chk("g dist", r1(hypot(*G))==296.9 and round(150**2+210**2-2*150*210*cos(R(110)))==88147)
chk("g angle", r1(ang((0,0),G1,G))==110.0 and r1(ang(G1,(0,0),G))==41.7 and round(210*sin(R(110))/hypot(*G),4)==0.6647)
chk("g brg", r1(brg(G))==111.7 and r1((brg(G)+180)%360)==291.7)
Q=vec(35,260); Rr=vec(comp_to_true('S',70,'E'),340); QR=sub(Rr,Q)
chk("h QR", r1(hypot(*QR))==370.7 and round(260**2+340**2-2*260*340*cos(R(75)))==137441)
chk("h angle Q", r1(ang((0,0),Q,Rr))==62.4 and round((260**2+hypot(*QR)**2-340**2)/(2*260*hypot(*QR)),3)==0.464)
chk("h brg", r1(brg(QR))==152.6 and true_to_comp(brg(QR))[0:3:2]==('S','E') and r1(true_to_comp(brg(QR))[1])==27.4)
