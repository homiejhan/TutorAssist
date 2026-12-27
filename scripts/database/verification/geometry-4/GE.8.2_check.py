from fractions import Fraction as F
import math, sympy as sp
def area(P):
    return abs(sum(P[i][0]*P[(i+1)%3][1]-P[(i+1)%3][0]*P[i][1] for i in range(3)))/2
def dist(P,Q): return math.hypot(P[0]-Q[0],P[1]-Q[1])
def heron(a,b,c):
    s=sp.Rational(a+b+c,2); return sp.sqrt(s*(s-a)*(s-b)*(s-c))
r=[]
# Example A: A(0,0) C(12,0), B at height 5 with AB=10
A=(0,0);C=(12,0);B=(math.sqrt(75),5)
r+=[abs(dist(A,B)-10)<1e-9, abs(area((A,B,C))-30)<1e-9]
# altitude from C to AB: 2*area/AB
r+=[abs(2*area((A,B,C))/dist(A,B)-6)<1e-9]
# Example B
P=(0,0);Q=(7,0);R=(10,4)
r+=[area((P,Q,R))==14, F(1,2)*10*4-F(1,2)*3*4==14]
# Example C
r+=[9**2+12**2==15**2, F(1,2)*9*12==54, F(108,15)==F(36,5)]
# Example D Heron 17 25 28 and altitude split
r+=[heron(17,25,28)==210, 8**2+15**2==17**2, 20**2+15**2==25**2, F(1,2)*28*15==210]
# Practice
r+=[F(1,2)*16*9==72]                                   # a
r+=[F(1,2)*7*10==35]                                   # b
r+=[area(((0,0),(6,0),(9,5)))==15]                      # c
r+=[F(2*42,12)==7]                                     # d
X=(0,0);Y=(15,0);Z=(3,16)
r+=[abs(dist(Y,Z)-20)<1e-9, area((X,Y,Z))==120, abs(2*area((X,Y,Z))/dist(Y,Z)-12)<1e-9]  # e
r+=[8**2+15**2==17**2, F(120,17)==F(2*60,17), round(120/17,2)==7.06]  # f
# g: equal heights 2, base 3 -> all areas 3 (checked against Corollary to Theorem 39)
r+=[area(((0,0),(3,0),(-0.6,2)))==area(((0,0),(3,0),(1.6,2)))==area(((0,0),(3,0),(6,2)))]
r+=[heron(9,10,17)==36, 17**2>9**2+10**2]              # h, obtuse
for i,x in enumerate(r): print(i,bool(x))
print(all(r))
