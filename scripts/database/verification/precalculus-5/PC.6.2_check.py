# Verification for PC.6.2 — recompute every result from the problem statements.
from math import *
import sympy as sp
R=radians
def chk(n,c): print(n, bool(c))
def heron(a,b,c):
    s=(a+b+c)/2; p=s*(s-a)*(s-b)*(s-c); return s,p
def area_coords(a,b,c):
    # independent: place triangle by coordinates (side c on x-axis), shoelace / base*height
    x=(b*b+c*c-a*a)/(2*c); y2=b*b-x*x
    return None if y2<=0 else 0.5*c*sqrt(y2)
# Example A
s,p=heron(9,13,16); chk("A s,p", s==19 and p==3420)
chk("A area", round(area_coords(9,13,16),1)==58.5 and round(sqrt(p),1)==58.5)
cosC=(81+169-256)/(2*9*13); chk("A cosC", abs(cosC+6/234)<1e-12 and round(degrees(acos(cosC)),1)==91.5)
chk("A s=38 wrong", round(sqrt(38*29*25*22),1)>700)
# Example B
s,p=heron(10,17,21); chk("B", s==24 and p==7056 and sqrt(p)==84 and abs(area_coords(10,17,21)-84)<1e-9)
chk("B altitude", 6**2+8**2==10**2 and 15**2+8**2==17**2 and 6+15==21)
# Example C
A1=0.5*8*11*sin(R(40)); c=sqrt(64+121-176*cos(R(40))); s,p=heron(8,11,c)
chk("C", round(A1,1)==28.3 and round(c*c,2)==50.18 and round(c,3)==7.084 and round(s,3)==13.042 and round(sqrt(p),1)==28.3)
# Example D
s1,p1=heron(40,55,62); s2,p2=heron(62,38,47)
chk("D tri1", s1==78.5 and round(sqrt(p1),1)==1082.5 and round(area_coords(40,55,62),1)==1082.5)
chk("D tri2", s2==73.5 and round(sqrt(p2),1)==891.7)
chk("D total", round(sqrt(p1)+sqrt(p2),1)==1974.3)
# Practice
s,p=heron(7,8,9); chk("a", s==12 and p==720 and sp.sqrt(720)==12*sp.sqrt(5) and round(sqrt(720),1)==26.8)
s,p=heron(6,25,29); chk("b", s==30 and p==3600)
s,p=heron(4.5,6.2,8.1); chk("c", abs(s-9.4)<1e-9 and abs(p-191.6096)<1e-6 and round(area_coords(4.5,6.2,8.1),1)==13.8)
s,p=heron(5,9,15); chk("d", s==14.5 and s-15==-0.5 and p<0 and 5+9<15)
chk("e", round(0.5*12*15*sin(R(128)),1)==70.9)
a=20*sin(R(48))/sin(R(65))
# independent: area = c^2 sinA sinB / (2 sinC)
chk("f", round(a,2)==16.40 and round(400*sin(R(48))*sin(R(67))/(2*sin(R(65))),1)==151.0)
s,p=heron(9,12,15); s2,p2=heron(15,10,7)
chk("g", p==2916 and sqrt(p)==54 and s2==16 and p2==864 and sp.sqrt(864)==12*sp.sqrt(6) and round(54+sqrt(864),1)==83.4)
AC2=900+1764-2520*cos(R(105)); AC=sqrt(AC2); s,p=heron(AC,35,28)
chk("h AC", round(AC2,1)==3316.2 and round(AC,2)==57.59)
chk("h parts", round(0.5*30*42*sin(R(105)),1)==608.5 and round(s,2)==60.29 and round(sqrt(p),1)==365.1)
# independent total via coordinates: B at origin, A on x-axis, C at 105 deg; D on far side of AC
Bp=sp.Matrix([0,0]); Ap=sp.Matrix([30,0]); Cp=sp.Matrix([42*cos(R(105)),42*sin(R(105))])
tot=0.5*30*42*sin(R(105))+area_coords(AC,35,28)
chk("h total", round(tot,1)==973.6)
