import sympy as sp, math
from fractions import Fraction as F
x=sp.symbols('x')
r=[]
def ang(P,Q,R):
    v=(P[0]-Q[0],P[1]-Q[1]);w=(R[0]-Q[0],R[1]-Q[1])
    return math.degrees(math.acos((v[0]*w[0]+v[1]*w[1])/math.hypot(*v)/math.hypot(*w)))
def tri(ab,bc,ca):
    A=(0,0);B=(ab,0);cx=(ab*ab+ca*ca-bc*bc)/(2*ab);C=(cx,math.sqrt(ca*ca-cx*cx));return A,B,C
# Example A: triangle 15,20,18 with D,E at 0.4 -> DE = 8; BC = 20
A,B,C=tri(15,20,18); D=(0.4*B[0],0.4*B[1]); E=(0.4*C[0],0.4*C[1])
r+=[abs(math.dist(D,E)-8)<1e-9, sp.solve(sp.Eq(8/x,sp.Rational(6,15)),x)==[20], abs(ang(A,D,E)-ang(A,B,C))<1e-9]
# Example B bowtie
E0=(0,0);A=(-8.062258,4);B=(3.937742,4);C=(-2.625162,-2.666667);D=(5.374838,-2.666667)
r+=[abs(math.dist(A,E0)-9)<1e-5, abs(math.dist(E0,D)-6)<1e-5, abs(math.dist(A,B)-12)<1e-5, abs(math.dist(D,C)-8)<1e-5]
r+=[abs(ang(B,A,D)-ang(C,D,A))<1e-4, sp.solve(sp.Eq(x/12,sp.Rational(6,9)),x)==[8]]   # alt interior angles at A and D
# Example C shadows
r+=[sp.solve(sp.Eq(x/14,sp.Rational(18,24)),x)==[sp.Rational(21,2)], abs(ang((0,10.5),(14,0),(0,0))-ang((16,1.8),(18.4,0),(16,0)))<1e-9]
# Example D mirror
r+=[abs(ang((0,1.5),(3,0),(0,0))-ang((15,6),(3,0),(15,0)))<1e-9, sp.solve(sp.Eq(x/sp.Rational(3,2),sp.Rational(12,3)),x)==[6]]
# Practice
r+=[180-40-75==65]                                              # a
r+=[180-52-71==57, 180-52-67==61, sorted([52,71,57])!=sorted([52,61,67])]  # b
r+=[sp.solve(sp.Eq(x/5,sp.Rational(10,4)),x)==[sp.Rational(25,2)]]          # c
A=(-6.0333,7.9749);B=(8.9667,7.9749);C=(2.4133,-3.19);D=(-3.5867,-3.19)
r+=[abs(math.dist(A,E0)-10)<1e-3, abs(math.dist(E0,C)-4)<1e-3, abs(math.dist(B,E0)-12)<1e-3, abs(math.dist(D,C)-6)<1e-3, abs(math.dist(A,B)-15)<1e-3, abs(math.dist(D,E0)-4.8)<1e-3]  # d (figure honest)
r+=[F(6,1)/F(4,10)==15, F(4,10)*12==F(24,5)]                    # d
r+=[F(12,8)*F(56,10)==F(84,10)]                                  # e
A=(0,0);B=(10,0);C=(8.034845,9.575556);D=(5,0);E=(2.571150,3.064178)
r+=[abs(ang(A,E,D)-ang(A,B,C))<1e-4, sp.solve(sp.Eq(sp.Rational(4,10),5/x),x)==[sp.Rational(25,2)], abs(math.dist(A,C)-12.5)<1e-5, abs(math.dist(A,E)-4)<1e-5]  # f
r+=[sp.solve(sp.Eq(x/42,sp.Rational(5,1)/sp.Rational(7,2)),x)==[60]]   # g
r+=[sp.solve(sp.Eq(x/sp.Rational(8,5),sp.Rational(9,1)/sp.Rational(6,5)),x)==[12]]  # h
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
