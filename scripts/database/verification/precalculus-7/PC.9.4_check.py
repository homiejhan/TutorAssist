# Independent check: classify by the eigen-structure of the quadratic part and the value of F at the
# center (for central conics), or vertex/focus by sympy solving; degenerate cases by factoring.
from sympy import *
x, y, Fs = symbols('x y F', real=True)
def central(F):
    s = solve([diff(F,x), diff(F,y)], [x,y], dict=True)[0]
    return s[x], s[y], F.subs(s)   # F(x,y) = A(x-h)^2 + C(y-k)^2 + F0
def kind(F):
    P = Poly(F, x, y); A = P.coeff_monomial(x**2); C = P.coeff_monomial(y**2)
    if A*C == 0: return 'parabola'
    h, k, F0 = central(F)
    if A*C > 0:
        if F0 == 0: return 'point'
        if sign(F0) == sign(A): return 'empty'
        return 'circle' if A == C else 'ellipse'
    return 'lines' if F0 == 0 else 'hyperbola'
out = []
E = [3*x**2+3*y**2-12*x+6*y-3, 4*x**2+9*y**2+16*x-18*y-11, x**2-4*y**2-4*x-24*y-36, 2*y**2-x+8*y+5]
out.append(("A", [kind(e) for e in E] == ['circle','ellipse','hyperbola','parabola']
            and simplify(E[1] - 36*((x+2)**2/9 + (y-1)**2/4 - 1)) == 0
            and simplify(E[2] - 4*((x-2)**2/4 - (y+3)**2 - 1)) == 0
            and simplify(E[3] - 2*((y+2)**2 - (x+3)/2)) == 0))
h,k,F0 = central(E[0]); out.append(("B", (h,k)==(2,-1) and -F0/3 == 6 and simplify(E[0].subs({x:2+sqrt(6),y:-1}))==0))
F = y**2-4*y-8*x+28
out.append(("C", simplify(F - ((y-2)**2 - 8*(x-3)))==0 and F.subs({x:5,y:6})==0 and sqrt((5-5)**2+(6-2)**2)==abs(5-1)))
F1 = 4*x**2-y**2-8*x-4*y; F2 = x**2+2*y**2-2*x+8*y+9; F3 = x**2+y**2+6*x+10
out.append(("D", kind(F1)=='lines' and simplify(F1 + (y-2*x+4)*(y+2*x)) == 0 and kind(F2)=='point' and central(F2)[:2]==(1,-2) and kind(F3)=='empty'))
Ea = [5*x**2+5*y**2-10*x+20*y+4, 7*x**2-3*y**2+14*x+12*y-20, 6*y**2-x+12*y+1, 2*x**2+9*y**2-8*x+18*y-1]
out.append(("a", [kind(e) for e in Ea] == ['circle','hyperbola','parabola','ellipse'] and -central(Ea[0])[2]/5 == Rational(21,5) and -central(Ea[1])[2]==15 and -central(Ea[3])[2]==18))
F = x**2+y**2+8*x-6*y+16; h,k,F0 = central(F); out.append(("b", (h,k)==(-4,3) and -F0==9))
F = x**2+6*x+4*y+1
# vertex: where dF/dx = 0 on curve; focus check by distance definition at a sample point
vx = solve(diff(F,x),x)[0]; vy = solve(F.subs(x,vx),y)[0]
px = 1; py = solve(F.subs(x,px),y)[0]
out.append(("c", (vx,vy)==(-3,2) and simplify(sqrt((px+3)**2+(py-1)**2) - abs(py-3))==0))
F = 9*x**2+4*y**2+54*x-8*y+49; h,k,F0 = central(F)
ys = sorted(solve(F.subs(x,h),y)); xs = sorted(solve(F.subs(y,k),x))
a = (ys[1]-ys[0])/2; b = (xs[1]-xs[0])/2
out.append(("d", kind(F)=='ellipse' and (h,k)==(-3,1) and ys==[-2,4] and sqrt(a**2-b**2)==sqrt(5)))
F = 16*x**2-9*y**2-64*x-18*y-89; h,k,F0 = central(F); xs = sorted(solve(F.subs(y,k),x))
m = symbols('m'); sl = set(solve(16 - 9*m**2, m))
out.append(("e", kind(F)=='hyperbola' and (h,k)==(2,-1) and xs==[-1,5] and sl=={Rational(4,3),-Rational(4,3)}))
F = x**2-9*y**2+4*x+18*y-5
out.append(("f", kind(F)=='lines' and simplify(F - (x+2-3*(y-1))*(x+2+3*(y-1)))==0 and solve([y-(x+5)/3, y-(1-x)/3],[x,y])=={x:-2,y:1}))
F = 2*x**2+y**2-4*x+6*y+11
out.append(("g", kind(F)=='point' and central(F)[:2]==(1,-3)))
G = x**2+4*y**2-2*x+8*y
h,k,G0 = central(G)   # G + F = (x-1)^2 + 4(y+1)^2 + G0 + F
out.append(("h", (h,k)==(1,-1) and -G0 == 5 and kind(G+4)=='ellipse' and kind(G+5)=='point' and kind(G+6)=='empty'))
for k_, v in out: print(k_, v)
