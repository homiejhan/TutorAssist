from sympy import *
def P2R(r,t): return (simplify(r*cos(t)), simplify(r*sin(t)))
def same(p,q): 
    a=P2R(*p); b=P2R(*q); return simplify(a[0]-b[0])==0 and simplify(a[1]-b[1])==0
def R2P(x,y):
    r=sqrt(x**2+y**2); t=atan2(y,x)
    t = t if t>=0 else t+2*pi
    return (simplify(r), simplify(t))
out=[]
# Example A
out.append(P2R(-2,pi/3)==(-1,-sqrt(3)))
out.append(P2R(-3,-pi/2)==(0,3))
x,y=P2R(3,5*pi/6); out.append(x<0 and y>0)
# Example B
p=(4,7*pi/6)
out += [same(p,(4,19*pi/6)), same(p,(-4,pi/6)), same(p,(4,-5*pi/6)), P2R(*p)==(-2*sqrt(3),-2)]
# Example C
out += [P2R(6,5*pi/3)==(3,-3*sqrt(3)), P2R(-4,3*pi/4)==(2*sqrt(2),-2*sqrt(2))]
# Example D
out.append(R2P(-3,-3*sqrt(3))==(6,4*pi/3))
r,t=R2P(-5,12); out.append(r==13 and abs(float(t)-1.966)<5e-4 and abs(float(t)*180/pi.evalf()-112.6)<0.05)
out.append(abs(float(atan(Rational(-12,5)))+1.176)<5e-4)
# Mistake bullet: (-1,-1)
out.append(R2P(-1,-1)[1]==5*pi/4)
# Practice (a)
out += [P2R(2,2*pi/3)==(-1,sqrt(3)), P2R(-3,pi/6)==(-3*sqrt(3)/2,Rational(-3,2)), P2R(1,-pi/2)==(0,-1)]
# (b)
p=(2,5*pi/6)
out += [same(p,(2,17*pi/6)), same(p,(-2,11*pi/6)), same(p,(2,-7*pi/6)), P2R(*p)==(-sqrt(3),1)]
# (c)
p=(-3,2*pi/3)
out += [same(p,(3,5*pi/3)), same(p,(3,-pi/3)), same(p,(-3,-4*pi/3)), not same(p,(3,pi/3)), P2R(*p)==(Rational(3,2),-3*sqrt(3)/2)]
# (d)
out += [P2R(8,7*pi/4)==(4*sqrt(2),-4*sqrt(2)), P2R(-2,5*pi/6)==(sqrt(3),-1), P2R(5,pi)==(-5,0)]
# (e)
out += [R2P(2*sqrt(3),-2)==(4,11*pi/6), R2P(-4,4)==(4*sqrt(2),3*pi/4), R2P(0,-7)==(7,3*pi/2)]
# (f)
r,t=R2P(-7,-24); out.append(r==25 and abs(float(t)-4.429)<5e-4)
out.append(abs(float(atan(Rational(24,7)))-1.287)<5e-4)
# (g)
x=15*cos(rad(210)); y=15*sin(rad(210)); out.append(abs(float(x)+13.0)<0.05 and y==Rational(-15,2))
r,t=R2P(9,-12); out.append(r==15 and abs(float(t*180/pi)-306.87)<0.005)
# (h) conceptual: theta in (pi/2,pi), r<0 -> direction theta+pi in (3pi/2, 2pi) = QIV; test numerically
xx,yy=P2R(-1,2*pi/3); out.append(xx>0 and yy<0)
for i,v in enumerate(out): print(i,bool(v))
print("ALL", all(out))
