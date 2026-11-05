import sympy as sp, math
r=[]
dil=lambda P,k,C=(0,0):(C[0]+k*(P[0]-C[0]),C[1]+k*(P[1]-C[1]))
# key figure: images are r=2 dilations
for P,Q in [((1,1.5),(2,3)),((2.2,2),(4.4,4)),((2,0.5),(4,1))]: r+=[dil(P,2)==Q]
# Theorem 46 numeric: altitude from B to AC scales by 2 (checked against Jacobs Theorem 46)
def alt(B,A,C):
    return abs((C[0]-A[0])*(B[1]-A[1])-(C[1]-A[1])*(B[0]-A[0]))/math.dist(A,C)
r+=[abs(alt((4.4,4),(2,3),(4,1))-2*alt((2.2,2),(1,1.5),(2,0.5)))<1e-12]
# Example A
k=sp.Rational(3,2); pts=[(-2,2),(2,4),(4,-2)]; img=[(-3,3),(3,6),(6,-3)]
r+=[all(dil(P,k)==Q for P,Q in zip(pts,img)), sp.sqrt(45)==k*sp.sqrt(20), sp.Rational(2,4)==sp.Rational(3,6)]
# Example B
C=(1,2); h=sp.Rational(1,2)
r+=[dil((7,8),h,C)==(4,5), dil((9,2),h,C)==(5,2), dil((3,5),h,C)==(2,sp.Rational(7,2)), sp.sqrt(72)==6*sp.sqrt(2), sp.sqrt(18)==3*sp.sqrt(2)]
# Example C: solve center from A->A', B->B'
x,y,kk=sp.symbols('x y k')
sol=sp.solve([x+kk*(1-x)-3, y+kk*(1-y)-4, x+kk*(3-x)-7, y+kk*(1-y)-4],[x,y,kk],dict=True)
r+=[sol==[{x:-1,y:-2,kk:2}]]
# Example D
A=(-3,1);B=(9,7); P=dil(B,sp.Rational(1,3),A); r+=[P==(1,3), sp.sqrt(20)*2==sp.sqrt(80)]
# Practice
r+=[dil((-4,6),sp.Rational(1,2))==(-2,3), dil((3,-5),3)==(9,-15)]                        # a
r+=[[dil(P,2) for P in [(1,1),(4,1),(4,3),(1,3)]]==[(2,2),(8,2),(8,6),(2,6)], 2*(3+2)==10, 2*(6+4)==20]  # b
r+=[sp.Rational(1,2)*2==1 and sp.Rational(1,2)*6==3, dil((-8,4),sp.Rational(1,2))==(-4,2)]  # c
r+=[dil((4,2),3,(2,1))==(8,4), sp.sqrt(45)==3*sp.sqrt(5)]                                # d
X=sp.symbols('X'); img=[dil((0,2),2),dil((1,5),2)]; m=sp.Rational(img[1][1]-img[0][1],img[1][0]-img[0][0])
r+=[img==[(0,4),(2,10)], m==3, img[0][1]==4]                                              # e
P=dil((10,8),sp.Rational(2,3),(-2,-1)); r+=[P==(6,5), math.dist((-2,-1),(6,5))==10, math.dist((6,5),(10,8))==5]  # f
img=[(-dil(P,3)[0],dil(P,3)[1]) for P in [(1,1),(3,1),(1,2)]]; r+=[img==[(-3,3),(-9,3),(-3,6)]]  # g
r+=[sp.Rational(480,12)==40, sp.Rational(5,2)*40==100]                                     # h
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
