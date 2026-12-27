import sympy as sp, math
from fractions import Fraction as F
r=[]
def tri(ab,bc,ca):
    A=(0,0);B=(ab,0);cx=(ab*ab+ca*ca-bc*bc)/(2*ab);C=(cx,math.sqrt(ca*ca-cx*cx));return A,B,C
def ang(P,Q,R):
    v=(P[0]-Q[0],P[1]-Q[1]);w=(R[0]-Q[0],R[1]-Q[1])
    return math.degrees(math.acos((v[0]*w[0]+v[1]*w[1])/math.hypot(*v)/math.hypot(*w)))
def sss(s1,s2):
    a=sorted(s1);b=sorted(s2); return len({F(y)/F(x) for x,y in zip(a,b)})==1
# SAS/SSS theorems numeric sanity (checked against Jacobs's statements p. 412): SSS-proportional triangles have equal angles
A,B,C=tri(4,5,3); D,E,G=tri(6,7.5,4.5)
r+=[abs(ang(B,A,C)-ang(E,D,G))<1e-9, abs(ang(A,B,C)-ang(D,E,G))<1e-9]
# Example A
r+=[sss([8,12,14],[21,12,18]), not sss([8,12,14],[12,18,20]), F(51,34)==F(3,2)]
# Example B
A,B,C=tri(15,17.5,20); D=(0.4*B[0],0.4*B[1]); E=(0.4*C[0],0.4*C[1])
r+=[F(6,15)==F(8,20)==F(2,5), abs(math.dist(D,E)-7)<1e-9, F(6,9)==F(8,12), abs(ang(A,D,E)-ang(A,B,C))<1e-9]
# Example C
r+=[F(9,6)==F(12,8)==F(3,2)]
# Example D figure
E0=(0,0);A=(-5.7956,1.5529);C=(3.8637,-1.0353);B=(6.1436,4.3018);D=(-4.0958,-2.8679)
r+=[abs(math.dist(A,E0)-6)<1e-3, abs(math.dist(C,E0)-4)<1e-3, abs(math.dist(B,E0)-7.5)<1e-3, abs(math.dist(D,E0)-5)<1e-3]
r+=[abs(math.dist(A,B)-1.5*math.dist(C,D))<2e-3, abs(ang(B,A,C)-ang(D,C,A))<1e-2]
# Practice
r+=[sss([5,7,9],[27,15,21])]                                    # a
r+=[not sss([6,9,12],[8,12,15])]                                # b
r+=[F(15,10)==F(21,14), abs(math.sqrt(100+196-280*math.cos(math.radians(48)))-10.4)<0.05, F(3,2)*F(104,10)==F(156,10)]  # c
# d: conceptual (checked against Jacobs's AA/SAS/SSS statements)
r+=[F(6,4)==F(9,6), F(3,2)*8==12, sss([4,6,8],[6,9,12])]         # e
r+=[F(5,15)==F(6,18), F(1,3)*21==7]                             # f
r+=[F(4,6)==F(6,9)]                                             # g
A,B,C=tri(6,9,7.5); D=(B[0]+4/9*(C[0]-B[0]),B[1]+4/9*(C[1]-B[1]))
r+=[abs(math.dist(B,D)-4)<1e-9, abs(ang(B,D,A)-ang(B,A,C))<1e-9]  # g figure: angle BDA = angle BAC
r+=[not sss([72,96,144],[4,5,8]), F(96,18)==F(16,3), sss([72,96,144],[4,F(16,3),8])]  # h
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
