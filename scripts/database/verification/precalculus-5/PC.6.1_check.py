# Verification for PC.6.1 — recompute from the problem statements.
from math import *
import numpy as np
R=radians; D=degrees
def solve_ssa(A,a,b):
    """All triangles with angle A, opposite side a, adjacent side b (via Law of Cosines quadratic,
    independent of the Law of Sines route used in the lesson)."""
    p_=-2*b*cos(R(A)); q_=b*b-a*a; disc=p_*p_-4*q_
    if disc< -1e-9: return []
    disc=0.0 if abs(disc)<1e-6 else disc
    cand=sorted({round((-p_+sg*sqrt(disc))/2,9) for sg in (1,-1)})
    out=[]
    for c in cand:
        if c<=1e-9: continue
        # angle B opposite b from Law of Cosines
        B=D(acos((a*a+c*c-b*b)/(2*a*c)))
        C=180-A-B
        out.append((B,C,c))
    return sorted(out,key=lambda t:t[0])
def r1(x): return round(x,1)
def chk(name,cond): print(name, bool(cond))

# Example A
s=solve_ssa(38,9,13)
chk("A h", r1(13*sin(R(38)))==8.0)
chk("A sinB", round(13*sin(R(38))/9,4)==0.8893)
chk("A two", len(s)==2)
chk("A tri1", (r1(s[0][0]),r1(s[0][1]),r1(s[0][2]))==(62.8,79.2,14.4))
chk("A tri2", (r1(s[1][0]),r1(s[1][1]),r1(s[1][2]))==(117.2,24.8,6.1))
chk("A quad coef", round(26*cos(R(38))/1,2)==20.49 and 169-81==88)
# Example B
s=solve_ssa(52,15,11)
chk("B one", len(s)==1)
chk("B sinB", round(11*sin(R(52))/15,4)==0.5779)
chk("B vals", (r1(s[0][0]),r1(s[0][1]),r1(s[0][2]))==(35.3,92.7,19.0))
chk("B supp", r1(52+180-D(asin(11*sin(R(52))/15)))==196.7)
chk("B ratio", r1(11/sin(R(s[0][0])))==19.0 and r1(15/sin(R(52)))==19.0)
# Example C
s=solve_ssa(64,7,10)
chk("C none", len(s)==0)
chk("C h", round(10*sin(R(64)),2)==8.99)
chk("C sin", round(10*sin(R(64))/7,2)==1.28)
chk("C disc", round(20*cos(R(64)),2)==8.77 and (20*cos(R(64)))**2-4*51<0)
# Example D
s=solve_ssa(118,14,9)
chk("D one", len(s)==1)
chk("D sin", round(9*sin(R(118))/14,4)==0.5676)
chk("D vals", (r1(s[0][0]),r1(s[0][1]),r1(s[0][2]))==(34.6,27.4,7.3))
chk("D supp", r1(180-s[0][0])==145.4)
# Practice
s=solve_ssa(30,8,16); chk("a", len(s)==1 and r1(s[0][0])==90.0 and r1(s[0][1])==60.0 and r1(s[0][2])==13.9 and abs(s[0][2]-8*sqrt(3))<1e-6)
s=solve_ssa(58,6,9); chk("b", len(s)==0 and round(9*sin(R(58)),2)==7.63 and round(9*sin(R(58))/6,2)==1.27)
s=solve_ssa(32,11,16); chk("c", len(s)==2 and [ (r1(x),r1(y),r1(z)) for x,y,z in s]==[(50.4,97.6,20.6),(129.6,18.4,6.6)] and round(16*sin(R(32))/11,4)==0.7708 and round(16*sin(R(32)),2)==8.48)
s=solve_ssa(57,20,17); chk("d", len(s)==1 and (r1(s[0][0]),r1(s[0][1]),r1(s[0][2]))==(45.5,77.5,23.3) and round(17*sin(R(57))/20,4)==0.7129)
s=solve_ssa(124,18,11); chk("e", len(s)==1 and (r1(s[0][0]),r1(s[0][1]),r1(s[0][2]))==(30.4,25.6,9.4) and round(11*sin(R(124))/18,4)==0.5066)
s=solve_ssa(105,9,12); chk("f", len(s)==0 and round(12*sin(R(105))/9,2)==1.29)
# (g) conceptual — checked against Foerster-AT §15-6 Triangle Techniques; numeric parts:
s=solve_ssa(35,6,9); chk("g iv", len(s)==2 and round(9*sin(R(35)),2)==5.16 and 180-40-75==65)
# (h) A=35, a=4, c=6 (c plays the adjacent role)
s=solve_ssa(35,4,6)
chk("h", len(s)==2 and sorted(r1(t[2]) for t in s)==[2.9,7.0])
# angle at C (opposite c=6) via sines; B and AC
sC=6*sin(R(35))/4; C1=D(asin(sC)); C2=180-C1
chk("h angles", round(sC,4)==0.8604 and r1(C1)==59.4 and r1(C2)==120.6 and r1(180-35-C1)==85.6 and r1(180-35-C2)==24.4)
chk("h roots", sorted(round(t[2],2) for t in s)==[2.88,6.95])
# figure coordinates for Example A
chk("fig B1,B2", abs(13*cos(R(38))+sqrt(81-(13*sin(R(38)))**2)-14.36)<0.005 and abs(13*cos(R(38))-sqrt(81-(13*sin(R(38)))**2)-6.128)<0.005)
