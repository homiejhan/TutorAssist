from sympy import *
import math
t=symbols('t', real=True)
def P(p,v): return Matrix([simplify(c.subs(t,v)) for c in p])
def avg(p,a,b): return (P(p,b)-P(p,a))/(b-a)
out=[]
p=[2*t-1,t**2-3]
out.append(P(p,0)==Matrix([-1,-3]) and P(p,1)==Matrix([1,-2]) and P(p,2)==Matrix([3,1]) and P(p,2).norm()==sqrt(10) and abs(math.sqrt(10)-3.16)<0.005)
x=symbols('x'); out.append(simplify(p[1]-((p[0]+1)**2/4-3))==0)
# Ex B
d=P(p,3)-P(p,1); out.append(P(p,3)==Matrix([5,6]) and d==Matrix([4,8]) and avg(p,1,3)==Matrix([2,4]) and avg(p,1,3).norm()==2*sqrt(5) and abs(math.degrees(math.atan2(4,2))-63.4)<0.05 and abs(2*math.sqrt(5)-4.47)<0.005)
# Ex C
p=[3*cos(t),3*sin(t)]; out.append(simplify(sqrt(p[0]**2+p[1]**2))==3)
out.append(P(p,pi)-P(p,0)==Matrix([-6,0]) and avg(p,0,pi)==Matrix([-6/pi,0]) and abs(6/math.pi-1.91)<0.005 and avg(p,0,2*pi)==Matrix([0,0]) and abs(3*math.pi-9.42)<0.005)
# Ex D
p=[2+3*t,-1+4*t]; out.append(P(p,Rational(3,2))==Matrix([Rational(13,2),5]) and avg(p,0,Rational(3,2))==Matrix([3,4]))
# Practice
p=[t+1,t**2-4]; out.append(P(p,-1)==Matrix([0,-3]) and P(p,0)==Matrix([1,-4]) and P(p,2)==Matrix([3,0]) and P(p,2).norm()==3)
p=[t**3,2*t]; out.append(P(p,2)-P(p,1)==Matrix([7,2]) and avg(p,1,2)==Matrix([7,2]) and abs(math.sqrt(53)-7.280)<5e-4)
p=[4*cos(pi*t/2),4*sin(pi*t/2)]; out.append(avg(p,0,1)==Matrix([-4,4]) and abs(4*math.sqrt(2)-5.657)<5e-4 and avg(p,0,4)==Matrix([0,0]))
p=[-3+2*t,5-t]; out.append(P(p,4)==Matrix([5,1]))
p=[40*t,3+48*t-16*t**2]
out.append([P(p,v) for v in range(4)]==[Matrix([0,3]),Matrix([40,35]),Matrix([80,35]),Matrix([120,3])])
out.append(avg(p,0,1)==Matrix([40,32]) and avg(p,1,2)==Matrix([40,0]) and avg(p,2,3)==Matrix([40,-32]) and abs(math.degrees(math.atan2(32,40))-38.7)<0.05)
out.append(Matrix([3,-1])+3*Matrix([-2,4])==Matrix([-3,11]))
p=[t,4-t]; n2=expand(p[0]**2+p[1]**2); tm=solve(diff(n2,t),t)[0]
out.append(n2==2*t**2-8*t+16 and tm==2 and P(p,2)==Matrix([2,2]) and sqrt(n2.subs(t,2))==2*sqrt(2) and abs(2*math.sqrt(2)-2.828)<5e-4)
# (h) new: 2.5 laps of radius 50 in 90 s, starting at <50, 0>
w=Rational(5,2)*2*pi/90; p=[50*cos(w*t),50*sin(w*t)]
out.append(P(p,0)==Matrix([50,0]) and P(p,90)==Matrix([-50,0]) and P(p,90)-P(p,0)==Matrix([-100,0]))
out.append(avg(p,0,90)==Matrix([-Rational(10,9),0]) and abs(10/9-1.111)<5e-4)
out.append(abs(2.5*100*math.pi-785.398)<5e-4 and abs(250*math.pi/90-8.727)<5e-4)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
