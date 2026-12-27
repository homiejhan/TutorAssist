from sympy import *
import cmath, math
def cis(r,t): return r*(cos(t)+I*sin(t))
def eq(a,b):
    d=expand(a)-expand(b)
    return simplify(expand_complex(d))==0 or abs(complex(N(d,40)))<1e-25
D=lambda d: d*pi/180
out=[]
# spiral picture points
z=1.15*cmath.exp(1j*math.pi/4)
pts=[(1,0),(0.813,0.813),(0,1.322),(-1.075,1.075),(-1.749,0),(-1.422,-1.422),(0,-2.313),(1.881,-1.881),(3.059,0)]
out.append(all(abs(z**n-complex(*p))<1e-3 for n,p in enumerate(pts)))
# gold
out.append(7*5*pi/6-4*pi==11*pi/6 and sqrt(2)**10==32)
# Ex A
out.append(eq(cis(3,D(40))**3, -Rational(27,2)+27*sqrt(3)/2*I))
w=complex(N(cis(3,D(40)))); out.append(abs(w-(2.298+1.928j))<1e-3 and abs(w**3-(-13.5+23.383j))<1e-3)
# Ex B
z=-sqrt(3)+I; out.append(eq(z,cis(2,5*pi/6)) and eq(z**7,64*sqrt(3)-64*I) and eq(z**2,2-2*sqrt(3)*I) and eq(cis(4,5*pi/3),2-2*sqrt(3)*I))
# Ex C
out.append(eq(1-I,cis(sqrt(2),7*pi/4)) and expand((1-I)**20)==-1024 and 20*7*pi/4==35*pi and expand((1-I)**2)==-2*I)
# Ex D
z=1+sqrt(3)*I; out.append(eq(z**-4, -Rational(1,32)+sqrt(3)/32*I) and eq(z**4,-8-8*sqrt(3)*I))
# mistakes: modulus 27; odd n wrong quadrant flips sign
out.append(eq(cis(-2,5*pi/6)**7, -(z:= (-sqrt(3)+I))**7))
# Practice
out.append(eq(cis(2,D(15))**6, 64*I))
out.append(eq(cis(sqrt(3),pi/9)**6, -Rational(27,2)+27*sqrt(3)/2*I))
out.append(expand((1+I)**14)==-128*I and sqrt(2)**14==128 and 14*pi/4-2*pi==3*pi/2 and eq(cis(128,3*pi/2),-128*I) and expand((2*I)**7)==-128*I)  # (c) now (1+i)^14
z=-2-2*sqrt(3)*I; out.append(eq(z,cis(4,4*pi/3)) and eq(z**5,-512+512*sqrt(3)*I))
z=sqrt(3)-I; out.append(eq(z,cis(2,-pi/6)) and eq(z**-3, I/8) and eq(z**3,-8*I))
w=(2+1j)**5; out.append(abs(w-(-38+41j))<1e-9 and expand((2+I)**5)==-38+41*I and abs(5**2.5-55.902)<5e-4 and abs(5*math.atan(0.5)-2.3182)<5e-5 and abs(math.atan(.5)-0.4636)<5e-5)
# (g)
z=-1+I; n=next(k for k in range(1,20) if im(expand(z**k))==0); out.append(n==4 and expand(z**4)==-4 and expand(z**2)==-2*I)
# (h)
z=0.9*cmath.exp(1j*math.pi/6); n=next(k for k in range(1,50) if abs(cmath.phase(z**k))<1e-9 and (z**k).real>0)
out.append(n==12 and abs(abs(z**12)-0.282)<5e-4)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
