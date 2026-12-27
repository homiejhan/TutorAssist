from sympy import *
import math
def trig(z):
    z=nsimplify(z); r=sqrt(re(z)**2+im(z)**2); t=atan2(im(z),re(z)); t=t if t>=0 else t+2*pi
    return simplify(r), simplify(t)
def rect(r,t): return expand(simplify(r*(cos(t)+I*sin(t))))
out=[]
# Ex A
out.append([abs(Abs(z)) for z in [4-3*I,-4+5*I,-6,3*I]]==[5,sqrt(41),6,3])
# Ex B
out.append(trig(-3+3*sqrt(3)*I)==(6,2*pi/3)); out.append(trig(-5*I)==(5,3*pi/2))
out.append(rect(6,2*pi/3)==-3+3*sqrt(3)*I and rect(5,3*pi/2)==-5*I)
out.append(abs(3*math.sqrt(3)-5.196)<5e-4)
# Ex C
r,t=trig(-4-7*I); out.append(r==sqrt(65) and abs(float(t)-4.193)<5e-4 and abs(math.degrees(float(t))-240.3)<0.05 and abs(float(r)-8.062)<5e-4)
out.append(abs(math.atan(7/4)-1.052)<5e-4)
out.append(abs(math.sqrt(65)*math.cos(4.193)+4)<0.005 and abs(math.sqrt(65)*math.sin(4.193)+7)<0.005)
# Ex D
out.append(rect(8,rad(210))==-4*sqrt(3)-4*I)
w=5*(math.cos(2)+1j*math.sin(2)); out.append(abs(w.real+2.081)<5e-4 and abs(w.imag-4.546)<5e-4)
out.append(abs(math.cos(2)+0.4161)<5e-5 and abs(math.sin(2)-0.9093)<5e-5)
out.append(sqrt(48+16)==8)
# gold box
out.append(simplify(rect(-2,rad(30))-rect(2,rad(210)))==0)
# mistakes: -1-i arg 5pi/4 ; degree mode 5(cos2°+i sin2°)
out.append(trig(-1-I)[1]==5*pi/4)
d=5*(math.cos(math.radians(2))+1j*math.sin(math.radians(2))); out.append(abs(d.real-4.997)<5e-4 and abs(d.imag-0.174)<5e-4)
# Practice (a)
out.append([Abs(z) for z in [12-5*I,-6-8*I,2+7*I,-9]]==[13,10,sqrt(53),9])
# (b)
out.append(trig(5+5*I)==(5*sqrt(2),pi/4) and trig(sqrt(3)-I)==(2,11*pi/6) and trig(-4)==(4,pi) and trig(2*I)==(2,pi/2))
# (c)
r,t=trig(-7+24*I); out.append(r==25 and abs(float(t)-1.855)<5e-4)
r,t=trig(3-2*I); out.append(r==sqrt(13) and abs(float(t)-5.695)<5e-4 and abs(float(r)-3.606)<5e-4)
out.append(abs(math.atan(24/-7)+1.287)<5e-4 and abs(math.atan(-2/3)+0.588)<5e-4)
# (d)
out.append(rect(6,rad(150))==-3*sqrt(3)+3*I and rect(10,4*pi/3)==-5-5*sqrt(3)*I)
z=4*(math.cos(2.5)+1j*math.sin(2.5)); out.append(abs(z.real+3.205)<5e-4 and abs(z.imag-2.394)<5e-4)
# (e) new: -sqrt(3) - i; the student's pi/6 is the calculator angle atan(1/sqrt(3))
out.append(rect(2,pi/6)==sqrt(3)+I and trig(-sqrt(3)-I)==(2,7*pi/6) and rect(2,7*pi/6)==-sqrt(3)-I and atan((-1)/(-sqrt(3)))==pi/6)
# (f)
a=-3*(math.cos(math.radians(40))+1j*math.sin(math.radians(40))); b=3*(math.cos(math.radians(220))+1j*math.sin(math.radians(220)))
out.append(abs(a-b)<1e-12 and abs(a.real+2.298)<5e-4 and abs(a.imag+1.928)<5e-4)
# (g)
out.append(Abs(6-8*I)==10 and abs(math.degrees(math.atan2(-8,6))+53.1)<0.05 and abs(360+math.degrees(math.atan2(-8,6))-306.9)<0.05)
# (h) conceptual: |z|=4 circle; arg pi/3 ray -> check a sample
out.append(trig(2+2*sqrt(3)*I)[1]==pi/3 and Abs(4*(cos(1)+I*sin(1))).simplify()==4)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
