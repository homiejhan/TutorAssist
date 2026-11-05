import sympy as sp, math
from fractions import Fraction as F
x,y,a,b=sp.symbols('x y a b',positive=True)
r=[]
def solve1(eq): return sp.solve(eq,x)
# properties (symbolic): a/b=c/d -> forms
A,B,C,D=sp.symbols('A B C D',positive=True)
d=B*C/A  # from A/B = C/D -> D = BC/A
r+=[sp.simplify(A*d-B*C)==0, sp.simplify(A/C-B/d)==0, sp.simplify(B/A-d/C)==0, sp.simplify((A+B)/B-(C+d)/d)==0]
# Example A
r+=[solve1(sp.Eq((x+2)/6,(2*x-1)/9))==[8], F(10,6)==F(15,9)==F(5,3)]
# Example B
k=F(8,12); r+=[k==F(2,3), 9*k==6, 6*k==4, 10*k==F(20,3)]
# check the drawn quadrilaterals: sides of ABCD and PQRS
P=[(0,0),(12,0),(7.338231,7.698566),(1.736482,9.848078)]
Q=[(15,0),(23,0),(19.8922,5.1324),(16.1577,6.5654)]
sd=lambda S:[math.dist(S[i],S[(i+1)%4]) for i in range(4)]
r+=[all(abs(u-v)<1e-3 for u,v in zip(sd(P),[12,9,6,10])), all(abs(u-v)<2e-3 for u,v in zip(sd(Q),[8,6,4,20/3]))]
# Example C
s=sp.solve(sp.Eq(16*x,64),x)[0]; r+=[s==4, [4*s,5*s,7*s]==[16,20,28]]
# Example D
r+=[F(8,4)!=F(10,6), F(10,4)==F(15,6)==F(5,2), 4*15==6*10, 4*10!=6*8]
# Practice
r+=[solve1(sp.Eq(7/x,sp.Rational(21,12)))==[4]]                 # a
r+=[solve1(sp.Eq((x-2)/4,(x+4)/10))==[6]]                        # b
sol=sp.solve(sp.Eq(5*a,8*b),a)[0]; r+=[sp.simplify(sol/b)==sp.Rational(8,5), sp.simplify(sol/8-b/5)==0]  # c
t=sp.Rational(180,12); r+=[[2*t,3*t,7*t]==[30,45,105]]          # d
k=F(10,15); r+=[k==F(2,3), 12*k==8, 9*k==6]                      # e
r+=[solve1(sp.Eq((x+4)/8,sp.Rational(9,6)))==[8], sp.solve(sp.Eq(2*y+10,110),y)==[50]]  # f
# f figure: ABCD sides AB=6, BC=8, angle C=110, EFGH = 1.5x
P=[(0,0),(6,0),(3.9294,7.7274),(-1.0515,8.1632)]; Q=[(10,0),(19,0),(15.8942,11.5911),(8.4227,12.2448)]
def ang(P0,Q0,R0):
    v=(P0[0]-Q0[0],P0[1]-Q0[1]);w=(R0[0]-Q0[0],R0[1]-Q0[1])
    return math.degrees(math.acos((v[0]*w[0]+v[1]*w[1])/math.hypot(*v)/math.hypot(*w)))
r+=[abs(math.dist(P[1],P[2])-8)<1e-3, abs(ang(P[1],P[2],P[3])-110)<0.05, abs(math.dist(Q[1],Q[2])-12)<2e-3, abs(ang(Q[1],Q[2],Q[3])-110)<0.05]
r+=[F(10,5)!=F(13,8), F(13,8)==F('1.625')]                       # g (iii); (i),(ii) checked against Jacobs definition
r+=[F('9.5')*24==228, F(228,12)==19, F('3.25')*24==78, F(78,12)==F('6.5')]  # h
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
