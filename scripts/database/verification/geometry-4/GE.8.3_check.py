from fractions import Fraction as F
import math
def shoelace(P):
    n=len(P); return abs(sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)))/2
r=[]
# Example A: parallelogram AB=10 AD=8 angle 48.59 -> altitude DE = 8 sin(angle) ~ 6
r+=[abs(math.hypot(3.9,5.2)-6.5)<1e-9]
A=(0,0);B=(10,0);D=(3.9,5.2);C=(13.9,5.2)
area=shoelace([A,B,C,D]); r+=[abs(area-52)<1e-9, 10*6.5==65]
# altitude from B to line AD = 2*area(ABD)/AD
r+=[abs(2*shoelace([D,B,C])/6.5-8)<1e-9]
# Example B trapezoid bottom 14 top 8 height 5 offset 2
T=[(0,0),(14,0),(10,5),(2,5)]; r+=[shoelace(T)==55, F(1,2)*14*5+F(1,2)*8*5==55]
# Example C kite and rhombus
K=[(0,0),(4,3.5),(12,0),(4,-3.5)]; r+=[shoelace(K)==42, 2*F(1,2)*12*F(7,2)==42]
Rh=[(-12,0),(0,5),(12,0),(0,-5)]; r+=[shoelace(Rh)==120, 5**2+12**2==13**2, round(120/13,2)==9.23]
# Example D house
H=[(0,0),(10,0),(10,6),(5,10),(0,6)]; r+=[shoelace(H)==80, 2*F(1,2)*5*(6+10)==80]
# Practice
r+=[13*6==78, F(1,2)*8*(9+15)==96, F(1,2)*16*30==240]          # a b c
Kd=[(0,0),(4,5),(13,0),(4,-5)]; r+=[shoelace(Kd)==65]          # d
# e: sides 15, 9, altitude to 15 = 7.2 -> sin = 0.8; altitude to 9 = 15*0.8
r+=[abs(15*7.2-108)<1e-9, abs(15*(7.2/9)-12)<1e-9, abs(108/9-12)<1e-9]
b=F(2*84,7)-10; r+=[b==14]                                     # f
Ar=[(0,2),(8,2),(8,0),(13,4),(8,8),(8,6),(0,6)]; r+=[shoelace(Ar)==52]  # g
r+=[F(1,2)*90*(120+80)==9000, 9000*12==108000]                 # h
for i,x in enumerate(r): print(i,bool(x))
print(all(r))
