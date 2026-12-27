from sympy import *
import cmath, math
def cis(r,t): return r*(cos(t)+I*sin(t))
def eq(a,b):
    d=expand(a)-expand(b)
    return simplify(expand_complex(d))==0 or abs(complex(N(d,40)))<1e-25
D=lambda d: d*pi/180
def roots(w,n):  # independent: numeric roots of z^n - w
    z=symbols('z'); return [complex(N(s)) for s in Poly(z**n-w,z).nroots(n=30)]
def same_set(A,B): return len(A)==len(B) and all(any(abs(a-b)<1e-9 for b in B) for a in A)
out=[]
# Ex A
w=cis(81,D(240)); mine=[cis(3,D(a)) for a in (60,150,240,330)]
out.append(same_set([complex(N(m)) for m in mine], roots(w,4)))
out.append(eq(mine[0],Rational(3,2)+3*sqrt(3)/2*I) and eq(mine[1],-3*sqrt(3)/2+Rational(3,2)*I) and eq(mine[2],-Rational(3,2)-3*sqrt(3)/2*I) and eq(mine[3],3*sqrt(3)/2-Rational(3,2)*I))
out.append(eq(mine[1]**4,w))
# Ex B
w=4*sqrt(2)-4*sqrt(2)*I; out.append(eq(w,cis(8,7*pi/4)))
mine=[cis(2,7*pi/12),cis(2,5*pi/4),cis(2,23*pi/12)]
out.append(same_set([complex(N(m)) for m in mine], roots(w,3)))
v=[complex(N(m)) for m in mine]; out.append(abs(v[0]-(-0.518+1.932j))<1e-3 and eq(mine[1],-sqrt(2)-sqrt(2)*I) and abs(v[2]-(1.932-0.518j))<1e-3)
out.append(eq((-sqrt(2)-sqrt(2)*I)**3,w) and expand((1+I)**3)==-2+2*I)
# Ex C
mine=[complex(cmath.exp(2j*math.pi*k/5)) for k in range(5)]
out.append(same_set(mine, roots(1,5)))
out.append(abs(mine[1]-(0.309+0.951j))<1e-3 and abs(mine[2]-(-0.809+0.588j))<1e-3 and abs(mine[3]-(-0.809-0.588j))<1e-3 and abs(mine[4]-(0.309-0.951j))<1e-3)
# Ex D
x=symbols('x'); sols=solve(x**3+27,x)
mine=[Rational(3,2)+3*sqrt(3)/2*I,-3,Rational(3,2)-3*sqrt(3)/2*I]
out.append(same_set([complex(N(s)) for s in sols],[complex(N(m)) for m in mine]))
out.append(expand((x+3)*(x**2-3*x+9))==x**3+27)
# mistakes: k=n repeats
out.append(eq(cis(3,(D(240)+4*D(360))/4),cis(3,D(60))))
# Practice
out.append(same_set([complex(N(cis(7,D(a)))) for a in (50,230)], roots(cis(49,D(100)),2)))
mine=[1+sqrt(3)*I,-sqrt(3)+I,-1-sqrt(3)*I,sqrt(3)-I]
out.append(same_set([complex(N(m)) for m in mine], roots(cis(16,4*pi/3),4)) and all(eq(m,cis(2,a)) for m,a in zip(mine,[pi/3,5*pi/6,4*pi/3,11*pi/6])))
mine=[3*I,-3*sqrt(3)/2-Rational(3,2)*I,3*sqrt(3)/2-Rational(3,2)*I]
out.append(same_set([complex(N(m)) for m in mine], roots(-27*I,3)) and eq(-27*I,cis(27,3*pi/2)))
w=-5+12*I; out.append(same_set([2+3j,-2-3j], roots(w,2)) and abs(float(pi-atan(Rational(12,5)))-1.9656)<5e-5 and abs(float((pi-atan(Rational(12,5)))/2)-0.9828)<5e-5 and abs(float((pi-atan(Rational(12,5)))/2+pi)-4.1244)<5e-5)
mine=[1,sqrt(2)/2+sqrt(2)/2*I,I,-sqrt(2)/2+sqrt(2)/2*I,-1,-sqrt(2)/2-sqrt(2)/2*I,-I,sqrt(2)/2-sqrt(2)/2*I]
out.append(same_set([complex(N(m)) for m in mine], roots(1,8)))
mine=[sqrt(2)+sqrt(2)*I,-sqrt(2)+sqrt(2)*I,-sqrt(2)-sqrt(2)*I,sqrt(2)-sqrt(2)*I]
out.append(same_set([complex(N(m)) for m in mine], roots(-16,4)) and expand((sqrt(2)+sqrt(2)*I)**2)==4*I)
mine=[complex(N(cis(2,D(a)))) for a in (18,90,162,234,306)]
out.append(same_set(mine, roots(32*I,5)))
out.append(abs(mine[0]-(1.902+0.618j))<1e-3 and abs(mine[2]-(-1.902+0.618j))<1e-3 and abs(mine[3]-(-1.176-1.618j))<1e-3 and abs(mine[4]-(1.176-1.618j))<1e-3)
w=cis(2,D(50))**3; out.append(eq(w,-4*sqrt(3)+4*I) and same_set([complex(N(cis(2,D(a)))) for a in (50,170,290)], roots(w,3)))
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
