from sympy import sqrt, Rational as R, sin, cos, tan, pi, simplify, nsimplify, N, rad
from math import isclose, radians
import math
from sympy import Integer
def ratios(opp, adj):
    opp, adj = Integer(opp), Integer(adj)
    hyp = sqrt(opp**2 + adj**2)
    return dict(sin=opp/hyp, cos=adj/hyp, tan=opp/adj, csc=hyp/opp, sec=hyp/adj, cot=adj/opp)
# special table
T = {30:dict(sin=R(1,2),cos=sqrt(3)/2,tan=sqrt(3)/3,csc=2,sec=2*sqrt(3)/3,cot=sqrt(3)),
     45:dict(sin=sqrt(2)/2,cos=sqrt(2)/2,tan=1,csc=sqrt(2),sec=sqrt(2),cot=1),
     60:dict(sin=sqrt(3)/2,cos=R(1,2),tan=sqrt(3),csc=2*sqrt(3)/3,sec=2,cot=sqrt(3)/3)}
ok=True
for d,row in T.items():
    a=rad(d)
    ok &= simplify(sin(a)-row['sin'])==0 and simplify(cos(a)-row['cos'])==0 and simplify(tan(a)-row['tan'])==0
    ok &= simplify(1/sin(a)-row['csc'])==0 and simplify(1/cos(a)-row['sec'])==0 and simplify(1/tan(a)-row['cot'])==0
print(ok)
# Example A: legs 8 (opp), 15 (adj)
r=ratios(8,15); print(sqrt(8**2+15**2)==17, r==dict(sin=R(8,17),cos=R(15,17),tan=R(8,15),csc=R(17,8),sec=R(17,15),cot=R(15,8)), r['sin']**2+r['cos']**2==1)
# Example B: tan = 2/3
r=ratios(2,3); print(simplify(r['sin']-2*sqrt(13)/13)==0, simplify(r['cos']-3*sqrt(13)/13)==0, simplify(r['csc']-sqrt(13)/2)==0, simplify(r['sec']-sqrt(13)/3)==0, r['cot']==R(3,2))
# Example C
print(simplify(1/cos(pi/6)-2*sqrt(3)/3)==0, simplify(1/tan(pi/4))==1, simplify(1/sin(pi/3)-2*sqrt(3)/3)==0, isclose(float(2*sqrt(3)/3),1.1547,abs_tol=5e-5))
# Example D
print(isclose(1/math.sin(radians(37)),1.6616,abs_tol=5e-5), isclose(1/math.tan(radians(72)),0.3249,abs_tol=5e-5), isclose(math.sin(radians(37)),0.6018,abs_tol=5e-5), isclose(math.tan(radians(72)),3.0777,abs_tol=5e-5), isclose(math.tan(radians(18)),1/math.tan(radians(72))),
      90-72==18, 90-25==65, isclose(math.cos(radians(18)),0.9511,abs_tol=5e-5), isclose(math.cos(radians(18)),math.sin(radians(72))))

# Practice
r=ratios(7,24); print(sqrt(7**2+24**2)==25, r==dict(sin=R(7,25),cos=R(24,25),tan=R(7,24),csc=R(25,7),sec=R(25,24),cot=R(24,7)))   # (a)
r=ratios(5,4); print(sqrt(16+25)==sqrt(41), simplify(r['sin']-5*sqrt(41)/41)==0, simplify(r['cos']-4*sqrt(41)/41)==0, r['tan']==R(5,4), simplify(r['csc']-sqrt(41)/5)==0, simplify(r['sec']-sqrt(41)/4)==0, r['cot']==R(4,5))  # (b)
print(sqrt(169-25)==12); r=ratios(12,5); print(r['sin']==R(12,13), r['tan']==R(12,5), r['csc']==R(13,12), r['sec']==R(13,5), r['cot']==R(5,12))   # (c)
print(simplify(sin(pi/3)-sqrt(3)/2)==0, simplify(cos(pi/4)-sqrt(2)/2)==0, simplify(tan(pi/6)-sqrt(3)/3)==0, simplify(1/cos(pi/3))==2, simplify(1/sin(pi/4)-sqrt(2))==0, simplify(1/tan(pi/6)-sqrt(3))==0)  # (d)
print(90-25==65, 90-70==20, 90-50==40, isclose(math.tan(radians(40)), 1/math.tan(radians(50))))   # (e)
print(isclose(1/math.cos(radians(52)),1.6243,abs_tol=5e-5), isclose(1/math.tan(radians(24)),2.2460,abs_tol=5e-5), isclose(math.cos(radians(52)),0.6157,abs_tol=5e-5), isclose(math.tan(radians(24)),0.44523,abs_tol=5e-6), isclose(1/0.44523,2.2460,abs_tol=5e-5))  # (f)
h=12*math.sin(radians(70)); d=12*math.cos(radians(70))
print(isclose(h,11.3,abs_tol=0.05), isclose(d,4.1,abs_tol=0.05), isclose(math.sin(radians(70)),0.9397,abs_tol=5e-5), isclose(math.cos(radians(70)),0.3420,abs_tol=5e-5), isclose(h*h+d*d,144))  # (h)
