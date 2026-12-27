# Verification for PC.6.6 — numpy component sums, linear solves; second methods noted inline.
from math import *
import numpy as np
R=radians; D=degrees
def chk(n,c): print(n, bool(c))
def V(m,th): return np.array([m*cos(R(th)), m*sin(R(th))])
def fromBearing(m,b): return np.array([m*sin(R(b)), m*cos(R(b))])   # independent of the theta conversion
nrm=np.linalg.norm
def dang(v): return D(atan2(v[1],v[0]))%360
def brg(v): return D(atan2(v[0],v[1]))%360
# Example A (bearings N50E = 050, S75E = 105)
F=fromBearing(3200,50)+fromBearing(2600,105)
chk("A comps", np.allclose(np.round(V(3200,40),1),[2451.3,2056.9]) and np.allclose(np.round(V(2600,-15),1),[2511.4,-672.9]) and np.allclose(np.round(F,1),[4962.7,1384.0]))
chk("A mag/dir", round(nrm(F))==5152 and round(dang(F),1)==15.6 and round(brg(F),1)==74.4)
chk("A LoC", round(sqrt(3200**2+2600**2-2*3200*2600*cos(R(125))))==5152)
# Example B
a=fromBearing(480,60); w=fromBearing(55,180); g=a+w
chk("B", np.allclose(np.round(a,2),[415.69,240]) and round(nrm(g),1)==455.0 and round(dang(g),1)==24.0 and round(brg(g),1)==66.0)
chk("B LoC", 480**2+55**2-2*480*55*0.5==207025 and sqrt(207025)==455)
# Example C: solve numerically for heading so that x-component is 0
from scipy.optimize import brentq
th=brentq(lambda t: 8*cos(R(t))+3, 90, 180)
chk("C heading", round(th,1)==112.0 and round(th-90,1)==22.0)
gs=(V(8,th)+np.array([3,0]))
chk("C speed/time", abs(gs[0])<1e-9 and round(gs[1],2)==7.42 and abs(gs[1]-sqrt(55))<1e-9 and round(0.5/gs[1],4)==0.0674 and round(0.5/gs[1]*60,1)==4.0)
# Example D: solve equilibrium as a linear system
A=np.array([[cos(R(145)),cos(R(50))],[sin(R(145)),sin(R(50))]]); T=np.linalg.solve(A,[0,150])
chk("D", round(T[0],1)==96.8 and round(T[1],1)==123.3 and round(cos(R(35))/cos(R(50)),4)==1.2744)
chk("D Lami", round(150*sin(R(40))/sin(R(85)),1)==96.8 and round(150*sin(R(55))/sin(R(85)),1)==123.3)
# Practice
F=V(45,20)+V(60,110); chk("a", np.allclose(np.round(F,2),[21.76,71.77]) and round(nrm(F),1)==75.0 and round(dang(F),1)==73.1)
F=np.array([5,-2])+np.array([-3,7])+np.array([4,1]); chk("b", (F==[6,6]).all() and round(nrm(-F),1)==8.5 and dang(-F)==225)
F=V(120,0)+V(90,48); chk("c", round(nrm(F),1)==192.2 and round(nrm(F)**2)==36953 and round(dang(F),1)==20.4 and round(90*sin(R(132))/nrm(F),4)==0.3479)
g=fromBearing(520,330)+fromBearing(70,90)
chk("d", np.allclose(np.round(g,2),[-190,450.33]) and round(nrm(g),1)==488.8 and round(dang(g),1)==112.9 and round(brg(g),1)==337.1)
v=np.array([2.5,6.0]); chk("e", nrm(v)==6.5 and round(brg(v),1)==22.6 and round(2.5*0.8/6,1)==0.3)
al=brentq(lambda a: 5*sin(R(a))-2,0,90); chk("f", round(al,1)==23.6 and round(sqrt(21),2)==4.58 and round(120/sqrt(21),1)==26.2)
A=np.array([[cos(R(150)),cos(R(60))],[sin(R(150)),sin(R(60))]]); T=np.linalg.solve(A,[0,80])
chk("g", abs(T[0]-40)<1e-9 and abs(T[1]-40*sqrt(3))<1e-9 and round(T[1],1)==69.3)
al=brentq(lambda a: (fromBearing(300,90+a)+fromBearing(40,0))[1], 0, 45)
gs=fromBearing(300,90+al)+fromBearing(40,0)
chk("h", round(al,1)==7.7 and round(90+al,1)==97.7 and round(gs[0],1)==297.3 and abs(sin(R(al))-2/15)<1e-12)
