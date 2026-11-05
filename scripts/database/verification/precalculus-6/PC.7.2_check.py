from sympy import *
t=symbols('theta'); x,y=symbols('x y')
def on(F, g):  # polar r=g(t) satisfies rectangular F(x,y)=0 identically
    e = F.subs({x:g*cos(t), y:g*sin(t)})
    return simplify(trigsimp(e))==0 or all(abs(complex(e.subs(t,v)).real)<1e-9 for v in [0.3,0.7,1.1,2.0,2.9,4.0,5.5])
def num_on(F,g):
    vals=[0.3,0.7,1.1,2.0,2.9,4.0,5.5]
    ok=True
    for v in vals:
        gv=g.subs(t,v)
        if gv.is_finite==False: continue
        e=F.subs({x:gv*cos(v), y:gv*sin(v)})
        ok = ok and abs(float(e))<1e-8
    return ok
out=[]
# Ex A
out.append(num_on(2*x-3*y-6, 6/(2*cos(t)-3*sin(t))))
out.append(num_on(x**2+(y-3)**2-9, 6*sin(t)))
out.append(2*3-0==6 and (6-3)**2==9)
# Ex B
out.append(num_on(y**2-8*x, 8*cot(t)*csc(t)))
out.append(simplify(8*cot(pi/4)*csc(pi/4)-8*sqrt(2))==0)
# Ex C
out.append(num_on(x**2+y**2-49, Integer(7)+0*t))
out.append(simplify(tan(2*pi/3)+sqrt(3))==0)
out.append(num_on(x+4, -4*sec(t)))
out.append((2*cos(2*pi/3), simplify(2*sin(2*pi/3)))==(-1,sqrt(3)))
# Ex D
g=4*cos(t)-6*sin(t)
out.append(num_on((x-2)**2+(y+3)**2-13, g))
# radius and pole
out.append(abs(sqrt(13).evalf()-3.61)<0.005 and (0-2)**2+(0+3)**2==13)
# theta in [0,pi] traces whole circle: check points at a few thetas cover; trivial: circle through pole, r=0 at tan=2/3
# mistakes: squaring r=4cos gives r^2=16cos^2 -- fine; theta=pi/4 with r=-2 is in QIII
out.append(-2*cos(pi/4)<0 and -2*sin(pi/4)<0)
# gold box r=6cos -> x^2+y^2=6x
out.append(num_on(x**2+y**2-6*x, 6*cos(t)))
# Practice
out.append(num_on(4*x+y-8, 8/(4*cos(t)+sin(t))))
out.append(num_on(y+3, -3*csc(t)))
out.append(num_on((x+4)**2+y**2-16, -8*cos(t)))
out.append(num_on(x**2+2*y, -2*tan(t)*sec(t)))
gv=-2*tan(-pi/4)*sec(-pi/4); px,py=gv*cos(-pi/4),gv*sin(-pi/4); out.append(simplify(px-2)==0 and simplify(py+2)==0 and simplify(px**2+2*py)==0)
out.append(num_on(x**2+y**2-36, Integer(6)+0*t))
out.append(simplify(tan(5*pi/6)+sqrt(3)/3)==0)
out.append(num_on(y-2, 2*csc(t)))
out.append(num_on(x**2+(y+5)**2-25, -10*sin(t)))
out.append(num_on((x-1)**2+(y-2)**2-5, 2*cos(t)+4*sin(t)))
out.append(num_on(y-2+x**2/8, 4/(1+sin(t))))
out.append(num_on((x-30)**2+y**2-900, 60*cos(t)) and 60*cos(pi/3)==30)
out.append((15-30)**2+675==900 and simplify((30*sin(pi/3))**2-675)==0)
for i,v in enumerate(out): print(i,bool(v))
print("ALL",all(out))
