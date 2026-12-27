import sympy as sp, math
r=[]
a,b,c=sp.symbols('a b c',positive=True)
# proof algebra: (a+b)^2 = 4*(ab/2) + c^2  =>  c^2 = a^2+b^2   (checked against Jacobs Theorem 42 proof)
r+=[sp.simplify(sp.solve(sp.Eq((a+b)**2, 4*a*b/2 + c**2), c)[0]**2 - (a**2+b**2))==0]
# figure: inner quadrilateral H(3,0) I(8,3) J(5,8) K(0,5) is a square of side sqrt(34)
H,I,J,K=(3,0),(8,3),(5,8),(0,5)
v=lambda P,Q:(Q[0]-P[0],Q[1]-P[1]); dot=lambda u,w:u[0]*w[0]+u[1]*w[1]
r+=[dot(v(H,I),v(H,K))==0, dot(v(I,J),v(I,H))==0, dot(v(H,I),v(H,I))==dot(v(I,J),v(I,J))==34]
# Example A
r+=[sp.sqrt(6**2+9**2)==3*sp.sqrt(13), round(math.sqrt(117),2)==10.82]
# Example B
r+=[sp.sqrt(14**2-6**2)==4*sp.sqrt(10), round(math.sqrt(160),2)==12.65, abs(math.sqrt(160)-12.649111)<1e-6]
# Example C
r+=[sp.sqrt(72**2+30**2)==78, 72+30-78==24]
# Example D
h=sp.sqrt(8**2-4**2); r+=[h==4*sp.sqrt(3), sp.Rational(1,2)*8*h==16*sp.sqrt(3), sp.sqrt(12*4*4*4)==16*sp.sqrt(3), round(float(16*sp.sqrt(3)),2)==27.71]
# mistakes
r+=[round(math.sqrt(14**2+6**2),1)==15.2]
# Practice
r+=[sp.sqrt(12**2+35**2)==37]                                       # a
r+=[sp.sqrt(74)==sp.sqrt(74), round(math.sqrt(74),2)==8.60]         # b
r+=[sp.sqrt(121-25)==4*sp.sqrt(6), round(math.sqrt(96),2)==9.80]    # c
r+=[sp.sqrt(162)==9*sp.sqrt(2), round(math.sqrt(162),2)==12.73]     # d
r+=[sp.sqrt(116)==2*sp.sqrt(29), round(math.sqrt(116),2)==10.77]    # e
h=sp.sqrt(144-36); A=sp.Rational(1,2)*12*h
r+=[h==6*sp.sqrt(3), round(float(h),2)==10.39, A==36*sp.sqrt(3), round(float(A),2)==62.35, sp.sqrt(18*6*6*6)==36*sp.sqrt(3)]  # f
r+=[23**2==529, 4*sp.Rational(1,2)*8*15==240, 529-240==289, sp.sqrt(289)==17, 64+225==289]  # g
r+=[sp.sqrt(400-324)==2*sp.sqrt(19), round(math.sqrt(76),2)==8.72]  # h
for i,x in enumerate(r): print(i,bool(x))
print(all(r))
