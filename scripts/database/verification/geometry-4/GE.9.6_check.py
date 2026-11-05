import sympy as sp, math
from fractions import Fraction as F
r=[]
def shoe(P):
    n=len(P); return abs(sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)))/2
# key figure: DEF = 2x ABC; four congruent pieces (checked against Jacobs Theorem 48)
def tri(ab,bc,ca,off=0):
    A=(off,0);B=(off+ab,0);cx=(ab*ab+ca*ca-bc*bc)/(2*ab);C=(off+cx,math.sqrt(ca*ca-cx*cx));return A,B,C
s=tri(3,2.6,2.2); L=tri(6,5.2,4.4,5.5)
r+=[abs(shoe(L)-4*shoe(s))<1e-9]
# Example A
k=F(15,6); r+=[k==F(5,2), k*24==60, k*k*24==150, 15+20+25==60, F(1,2)*15*20==150, 15**2+20**2==25**2]
# Example B
r+=[F(108,48)==F(9,4), sp.sqrt(sp.Rational(9,4))==sp.Rational(3,2), F(3,2)*30==45, F(3,2)**2*48==108]
# Example C
r+=[sp.sqrt(sp.Rational(18,50))==sp.Rational(3,5), F(3,5)*15==9, F(9,15)**2==F(18,50)]
r+=[abs(shoe([(0,0),(15,0),(5,6.666667)])-50)<1e-4, shoe([(19,0),(28,0),(22,4)])==18]
# Example D
r+=[F(7,2)*4==14, 2*7==14]
# mistakes
r+=[F(9,4)*30==F(135,2)]
# Practice
r+=[3*14==42, 9*10==90]                                                   # a
r+=[F(65,26)==F(5,2), F(250,40)==F(25,4)]                                 # b
r+=[sp.sqrt(sp.Rational(24,54))==sp.Rational(2,3)]                        # c
r+=[80*F(49,16)==245]                                                     # d
r+=[F(60,36)==F(5,3), 72*F(25,9)==200]                                    # e
A,B,C=tri(8,7,5.5); D=((A[0]+B[0])/2,(A[1]+B[1])/2); E=((A[0]+C[0])/2,(A[1]+C[1])/2)
r+=[abs(shoe([A,D,E])*4-shoe([A,B,C]))<1e-9, F(52,4)==13, 52-13==39]      # f
r+=[F(1,2)*2*4==4, F(1,2)*6*12==36]                                       # g
r+=[F(8*50,100)*F(320,100)==F(64,5), F(8*64,10)*2500==128000, F(128000,10000)==F(64,5)]  # h: 4 m * 3.2 m = 12.8
for i,v in enumerate(r): print(i,bool(v))
print(all(r))
