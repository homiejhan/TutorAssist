from sympy import *
import cmath, math
def cis(r,t): return r*(cos(t)+I*sin(t))
def eq(a,b): return simplify(expand_complex(a-b))==0
def trig(z):
    r=simplify(Abs(z)); t=atan2(im(z),re(z)); t=t if t>=0 else t+2*pi
    return r, simplify(t)
D=lambda d: d*pi/180
out=[]
# Ex A
p=cis(3,D(65))*cis(4,D(85)); out.append(eq(p,cis(12,D(150))) and eq(cis(12,D(150)),-6*sqrt(3)+6*I))
z1=complex(N(cis(3,D(65)))); z2=complex(N(cis(4,D(85))))
out.append(abs(z1-(1.268+2.719j))<1e-3 and abs(z2-(0.349+3.985j))<1e-3 and abs(z1*z2-(-10.392+6j))<1e-3)
# Ex B
q=cis(15,7*pi/6)/cis(5,pi/3); out.append(eq(q,cis(3,5*pi/6)) and eq(cis(3,5*pi/6),-3*sqrt(3)/2+Rational(3,2)*I))
# Ex C
z=1+sqrt(3)*I; w=-2+2*I
out.append(trig(z)==(2,pi/3) and trig(w)==(2*sqrt(2),3*pi/4))
out.append(eq(z*w,cis(4*sqrt(2),13*pi/12)) and eq(z/w,cis(sqrt(2)/2,19*pi/12)))
out.append(eq(expand(z*w),(-2-2*sqrt(3))+(2-2*sqrt(3))*I) and abs(complex(N(z*w))-(-5.464-1.464j))<1e-3)
# Ex D
z=3+I; w=2*I; out.append(eq(cis(2,pi/2),2*I) and expand(w*z)==-2+6*I and Abs(w*z)==2*sqrt(10) and 3*(-2)+1*6==0)
# gold
out.append(eq(cis(3,D(20))*cis(2,D(40)),cis(6,D(60))))
# mistakes: conjugate claim with Ex B numbers
wrong=cis(3,pi/3-7*pi/6); out.append(eq(wrong,conjugate(cis(3,5*pi/6))))
out.append(eq(cis(-5,D(20)),cis(5,D(200))) and eq(cis(5,D(-30)),cis(5,D(330))))
# Practice
out.append(eq(cis(5,D(110))*cis(2,D(70)),-10))
out.append(eq(cis(4,5*pi/8)*cis(3,7*pi/8),-12*I))
q=cis(20,pi/4)/cis(4,2*pi/3); out.append(eq(q,cis(5,19*pi/12)) and abs(complex(N(q))-(1.294-4.830j))<1e-3)
q=cis(18,D(300))/cis(6,D(75)); out.append(eq(q,-3*sqrt(2)/2-3*sqrt(2)/2*I))
z=sqrt(3)+I; w=-1-I
out.append(trig(z)==(2,pi/6) and trig(w)==(sqrt(2),5*pi/4))
out.append(eq(z*w,cis(2*sqrt(2),17*pi/12)) and eq(z/w,cis(sqrt(2),11*pi/12)))
out.append(eq(expand(z*w),(1-sqrt(3))+(-1-sqrt(3))*I) and abs(complex(N(z*w))-(-0.732-2.732j))<1e-3 and eq(cis(2*sqrt(2),D(255)),z*w))
w=cis(3,pi/4); out.append(eq(w,3*sqrt(2)/2*(1+I)) and eq(w*(2+2*I),6*sqrt(2)*I))
z1=cis(6,D(100)); prod=cis(18,D(40)); z2=prod/z1; out.append(eq(z2,cis(3,D(300))) and eq(z2,Rational(3,2)-3*sqrt(3)/2*I))
g=complex(N(cis(5,D(20))*cis(0.8,D(35)))); out.append(abs(g-(2.29+3.28j))<0.006 and abs(abs(g)-4)<1e-9 and abs(math.degrees(cmath.phase(g))-55)<1e-9)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
