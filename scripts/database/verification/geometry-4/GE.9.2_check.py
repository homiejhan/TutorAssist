import sympy as sp, math
from fractions import Fraction as F
x,y=sp.symbols('x y')
r=[]
# Side-splitter numerically: random triangle, D,E at fraction t -> AD/DB = AE/EC (checked against Jacobs Theorem 44)
A=(1.3,4.1);B=(0,0);C=(6.2,0.4);t=0.37
D=(A[0]+t*(B[0]-A[0]),A[1]+t*(B[1]-A[1]));E=(A[0]+t*(C[0]-A[0]),A[1]+t*(C[1]-A[1]))
r+=[abs(math.dist(A,D)/math.dist(D,B)-math.dist(A,E)/math.dist(E,C))<1e-12]
# Angle bisector theorem numeric check on triangle AB=6 BC=7 CA=4.5
def tri(ab,bc,ca):
    A=(0,0);B=(ab,0);cx=(ab*ab+ca*ca-bc*bc)/(2*ab);C=(cx,math.sqrt(ca*ca-cx*cx));return A,B,C
A,B,C=tri(6,7,4.5); D=(B[0]+6/10.5*(C[0]-B[0]),B[1]+6/10.5*(C[1]-B[1]))
def ang(P,Q,R):
    v=(P[0]-Q[0],P[1]-Q[1]);w=(R[0]-Q[0],R[1]-Q[1])
    return math.degrees(math.acos((v[0]*w[0]+v[1]*w[1])/math.hypot(*v)/math.hypot(*w)))
r+=[abs(ang(B,A,D)-ang(D,A,C))<1e-9]
# Example A
r+=[sp.solve(sp.Eq(sp.Rational(8,6),10/x),x)==[sp.Rational(15,2)], F(8,14)==F(10,1)/F(35,2)==F(4,7)]
# Example B
r+=[F(9,6)==F(12,8), F(9,6)!=F(12,9), 9*8==6*12, 9*9!=6*12]
# Example C
r+=[sp.solve(sp.Eq(sp.Rational(40,60),50/x),x)==[75], math.isclose(math.dist((5,0),(8,4)),5), math.isclose(math.dist((8,4),(12.5,10)),7.5)]
# Example D: check angle bisector with sides 12, 15, 8 and D at 0.6
A,B,C=tri(12,15,8); D=(B[0]+0.6*(C[0]-B[0]),B[1]+0.6*(C[1]-B[1]))
r+=[sp.solve(sp.Eq(x/(15-x),sp.Rational(12,8)),x)==[9], abs(ang(B,A,D)-ang(D,A,C))<1e-9]
# Practice
r+=[sp.solve(sp.Eq(sp.Rational(5,10),4/x),x)==[8]]                     # a
r+=[sp.solve(sp.Eq(sp.Rational(6,16),x/24),x)==[9], 6*24==144, 16-6==10, 24-9==15, F(6,10)==F(9,15)]   # b
r+=[sp.solve(sp.Eq(4/x,6/(x+3)),x)==[6]]                                # c
r+=[F(10,4)!=F(15,7), 10*7==70, 4*15==60]                               # d
r+=[sp.solve(sp.Eq(sp.Rational(75,100),6/x),x)==[8], math.isclose(math.dist((0,0),(4.5,6)),7.5), math.isclose(math.dist((4.5,6),(10.5,14)),10)]  # e
r+=[sp.solve(sp.Eq(y/(18-y),sp.Rational(10,14)),y)==[sp.Rational(15,2)], 18-7.5==10.5]  # f
A,B,C=tri(9,10,6); D=(B[0]+0.6*(C[0]-B[0]),B[1]+0.6*(C[1]-B[1]))
r+=[sp.solve(sp.Eq((x+2)/x,sp.Rational(9,6)),x)==[4], abs(ang(B,A,D)-ang(D,A,C))<1e-9]  # g
r+=[sp.solve(sp.Eq(x/25,sp.Rational(12,20)),x)==[15], F(12,8)==F(15,10)]  # h
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
