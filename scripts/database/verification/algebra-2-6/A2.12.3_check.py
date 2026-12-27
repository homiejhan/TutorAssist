from sympy import sqrt, Rational as R, Integer, simplify, sin, cos, tan, rad, zoo, nan, oo
from math import isclose, degrees, atan2
# checked against Foerster-AT §13-3 definitions (sin=y/r etc.) and §13-2 reference-angle rules.
def six(x, y):
    x, y = Integer(x) if isinstance(x,int) else x, Integer(y) if isinstance(y,int) else y
    r = sqrt(x**2 + y**2)
    d = {}
    d['sin']=y/r; d['cos']=x/r
    d['tan']= y/x if x!=0 else 'undef'
    d['csc']= r/y if y!=0 else 'undef'
    d['sec']= r/x if x!=0 else 'undef'
    d['cot']= x/y if y!=0 else 'undef'
    return d
def eq(a,b): return a==b if isinstance(a,str) or isinstance(b,str) else simplify(a-b)==0
def ref(t):
    c=t%360
    if c%90==0: return None
    q=int(c//90)
    return [c, 180-c, c-180, 360-c][q]
def quad(t):
    c=t%360; return None if c%90==0 else ["I","II","III","IV"][int(c//90)]

# Example A
d=six(-3,4); print(all(eq(d[k],v) for k,v in dict(sin=R(4,5),cos=R(-3,5),tan=R(-4,3),csc=R(5,4),sec=R(-5,3),cot=R(-3,4)).items()), isclose(degrees(atan2(4,-3)),126.87,abs_tol=0.01))
# Example B
print(ref(210)==30, quad(210)=="III", eq(sin(rad(210)),R(-1,2)), ref(300)==60, quad(300)=="IV", eq(cos(rad(300)),R(1,2)), (-135)%360==225, ref(225)==45, eq(tan(rad(-135)),1))
# Example C
d=six(-sqrt(3),1); print(ref(150)==30, all(eq(d[k],v) for k,v in dict(sin=R(1,2),cos=-sqrt(3)/2,tan=-sqrt(3)/3,csc=2,sec=-2*sqrt(3)/3,cot=-sqrt(3)).items()),
      eq(sin(rad(150)),R(1,2)), eq(cos(rad(150)),-sqrt(3)/2), eq(tan(rad(150)),-sqrt(3)/3))
# Example D
print(eq(six(-1,0)['cos'],-1), eq(six(-1,0)['tan'],0), six(0,1)['sec']=='undef', 450%360==90, eq(six(0,1)['sin'],1), (-270)%360==90, eq(six(0,1)['cot'],0))
# quadrantal table
tab={0:(1,0),90:(0,1),180:(-1,0),270:(0,-1)}
exp={0:dict(sin=0,cos=1,tan=0,csc='undef',sec=1,cot='undef'),90:dict(sin=1,cos=0,tan='undef',csc=1,sec='undef',cot=0),
     180:dict(sin=0,cos=-1,tan=0,csc='undef',sec=-1,cot='undef'),270:dict(sin=-1,cos=0,tan='undef',csc=-1,sec='undef',cot=0)}
print(all(all(eq(six(*tab[t])[k],v) for k,v in exp[t].items()) for t in tab))

# Practice
d=six(5,-12); print(all(eq(d[k],v) for k,v in dict(sin=R(-12,13),cos=R(5,13),tan=R(-12,5),csc=R(-13,12),sec=R(13,5),cot=R(-5,12)).items()))   # (a)
d=six(-2,-2); print(eq(d['sin'],-sqrt(2)/2), eq(d['cos'],-sqrt(2)/2), eq(d['tan'],1))                                                       # (b)
print(ref(135)==45, ref(250)==70, ref(-60)==60, ref(400)==40)                                                                                 # (c)
print(quad(-30)=="IV", quad(210)=="III")                                                                                                       # (d)
print(eq(sin(rad(135)),sqrt(2)/2), eq(cos(rad(210)),-sqrt(3)/2), eq(tan(rad(300)),-sqrt(3)), eq(1/cos(rad(315)),sqrt(2)), ref(315)==45, eq(1/sin(rad(225)),-sqrt(2)), eq(1/tan(rad(330)),-sqrt(3)))  # (e)
d=six(-1,-sqrt(3)); print(ref(240)==60, all(eq(d[k],v) for k,v in dict(sin=-sqrt(3)/2,cos=R(-1,2),tan=sqrt(3),csc=-2*sqrt(3)/3,sec=-2,cot=sqrt(3)/3).items()))  # (f)
print(360%360==0, eq(six(1,0)['cos'],1), eq(six(0,-1)['sin'],-1), 720%360==0, eq(six(1,0)['tan'],0), six(-1,0)['csc']=='undef', 540%360==180, eq(six(-1,0)['sec'],-1), six(1,0)['cot']=='undef')  # (g)
print(sqrt(25-9)==4, eq(six(4,-3)['cos'],R(4,5)), eq(six(4,-3)['tan'],R(-3,4)), eq(six(4,-3)['sin'],R(-3,5)))                                 # (h)
