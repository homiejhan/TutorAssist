import math
from sympy import *
out=[]
# Ex A
X=lambda t:2+3*t; Y=lambda t:-1+4*t
out.append((X(1.5),Y(1.5))==(6.5,5) and Y(0.25)==0 and X(0.25)==2.75 and math.hypot(3,4)==5)
out.append(abs(math.hypot(6.5-2.75,5)-6.25)<1e-12 and abs(6.25/1.25-5)<1e-12)
# Ex B
c=100*math.cos(math.radians(30)); s=100*math.sin(math.radians(30))
out.append(abs(c-50*math.sqrt(3))<1e-9 and abs(c-86.60)<0.005 and abs(s-50)<1e-9)
y=lambda t:4+s*t-16*t*t; x=lambda t:c*t
tp=s/32; out.append(abs(tp-1.5625)<1e-12 and abs(y(tp)-43.0625)<1e-9)
t=symbols('t'); r=[float(v) for v in solve(4+50*t-16*t**2,t)]; tl=max(r)
out.append(abs(tl-3.203)<5e-4 and min(r)<0 and abs(x(tl)-277.4)<0.05 and abs(tl-(50+math.sqrt(2756))/32)<1e-12)
out.append([ (round(x(k),1), round(y(k),1)) for k in (1,2,3)]==[(86.6,38.0),(173.2,40.0),(259.8,10.0)])
# Ex C
tf=250/c; out.append(abs(tf-2.887)<5e-4 and abs(tf-5/math.sqrt(3))<1e-12 and abs(y(tf)-15.0)<0.05 and y(tf)>10)
# Ex D
X=lambda t:3*math.cos(math.pi*t/2); Y=lambda t:3*math.sin(math.pi*t/2)
out.append(abs(X(1))<1e-12 and abs(Y(1)-3)<1e-12 and abs(X(3))<1e-12 and abs(Y(3)+3)<1e-12 and abs(X(2)+3)<1e-12 and abs(Y(2))<1e-12)
out.append(abs(X(4)-3)<1e-12 and all(abs(X(k/7)+3)>1e-6 for k in range(1,14)))
# mistakes
out.append(abs(math.cos(30)-0.154)<5e-4)
# (a)
X=lambda t:-4+2*t; Y=lambda t:2-t
out.append((X(3),Y(3))==(2,-1) and X(2)==0 and Y(2)==0 and abs(math.sqrt(5)-2.236)<5e-4)
# (b)
c=80*math.cos(math.radians(60)); s=80*math.sin(math.radians(60))
out.append(abs(c-40)<1e-9 and abs(s-40*math.sqrt(3))<1e-9 and abs(s*2-64-74.6)<0.05)
# (c)
tp=s/32; ym=s*tp-16*tp*tp; out.append(abs(tp-2.165)<5e-4 and abs(ym-75)<1e-9 and abs(2*tp-4.330)<5e-4 and abs(c*2*tp-173.2)<0.05)
# (d)
c=70*math.cos(math.radians(50)); s=70*math.sin(math.radians(50))
tl=(s+math.sqrt(s*s+192))/32; out.append(abs(c-44.995)<5e-4 and abs(s-53.623)<5e-4 and abs(tl-3.406)<5e-4 and abs(c*tl-153.3)<0.05 and abs(3+s*tl-16*tl*tl)<1e-9)
# (e)
c=120*math.cos(math.radians(25)); s=120*math.sin(math.radians(25)); tt=300/c; h=s*tt-16*tt*tt
out.append(abs(c-108.757)<5e-4 and abs(s-50.714)<5e-4 and abs(tt-2.758)<5e-4 and abs(h-18.1)<0.05 and h<20)
# (f)
X=lambda t:2*math.sin(math.pi*t); Y=lambda t:2*math.cos(math.pi*t)
out.append((X(0),Y(0))==(0,2) and abs(X(0.5)-2)<1e-12 and abs(Y(0.5))<1e-12 and abs(X(1.5)+2)<1e-12 and abs(Y(1.5))<1e-12)
cross=X(0.1)*(Y(0.1001)-Y(0.1))-Y(0.1)*(X(0.1001)-X(0.1)); out.append(cross<0)  # clockwise
# (g)
s_,u=symbols('s u'); sol=solve([1+2*s_-(7-u),3+s_-(-3+3*u)],[s_,u])
out.append(sol[s_]==Rational(12,7) and sol[u]==Rational(18,7) and (1+2*sol[s_],3+sol[s_])==(Rational(31,7),Rational(33,7)))
out.append(abs(12/7-1.714)<5e-4 and abs(18/7-2.571)<5e-4 and (1+2*2,3+2)==(5,5) and (7-2,-3+6)==(5,3))
# (h)
v=20*math.sin(math.pi/4); tp=v/9.8; out.append(abs(v-14.142)<5e-4 and abs(tp-1.443)<5e-4 and abs(1.5+v*tp-4.9*tp*tp-11.70)<0.005 and abs(1.5+200/19.6-11.70)<0.005)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
