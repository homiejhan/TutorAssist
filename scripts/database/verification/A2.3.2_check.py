"""Independent check for lesson A2.3.2 — recomputed from the problem statements."""
from sympy import symbols, solve, Rational, Eq, sqrt, N, discriminant, Poly, expand, simplify
import numpy as np
t, p, s, x, b, c = symbols('t p s x b c')

def vertex(expr, var):
    P = Poly(expand(expr), var); A, B, C = P.all_coeffs()
    h = -B/(2*A); return h, expr.subs(var, h)

# Example A
hA = -16*t**2 + 48*t + 6
print("A vertex", vertex(hA, t) == (Rational(3,2), 42))
roots = [N(r) for r in solve(hA, t)]
print("A landing ~3.12", any(abs(r - 3.12) < 0.005 for r in roots), "neg root ~-0.12", any(abs(r + 0.12) < 0.005 for r in roots))
print("A disc for h=50 is -512", discriminant(Poly(hA - 50, t)) == -512)
print("A h(0)=6,h(3)=6", hA.subs(t,0) == 6 and hA.subs(t,3) == 6)

# Example B
R = p*(300 + 25*(20 - p))
print("B attendance 800-25p", simplify(300 + 25*(20 - p) - (800 - 25*p)) == 0)
print("B vertex (16, 6400)", vertex(R, p) == (16, 6400))
print("B checks", R.subs(p,20) == 6000 and R.subs(p,15) == 6375)

# Example C
S = [20,30,40,50]; D = [40,75,120,175]
fd = [D[i+1]-D[i] for i in range(3)]; sd = [fd[i+1]-fd[i] for i in range(2)]
print("C diffs", fd == [35,45,55] and sd == [10,10])
sol = solve([Eq(Rational(1,20)*20**2 + b*20 + c, 40), Eq(Rational(1,20)*30**2 + b*30 + c, 75)], [b,c])
dC = Rational(1,20)*s**2 + sol[b]*s + sol[c]
print("C model 0.05s^2+s", sol == {b:1, c:0}, "a from 2nd diff", Rational(10, 2*10**2) == Rational(1,20))
print("C d(70)=315", dC.subs(s,70) == 315, "unused pts", dC.subs(s,40) == 120 and dC.subs(s,50) == 175)

# Example D regression
tt = np.array([0,0.5,1,1.5,2]); hh = np.array([1.5,10.1,16.8,20.3,22.0])
co = np.polyfit(tt, hh, 2)
print("D QuadReg", np.allclose(np.round(co,2), [-4.86, 19.95, 1.47]))
fdD = np.diff(hh); sdD = np.diff(fdD)
print("D diffs", np.allclose(np.round(fdD,1), [8.6,6.7,3.5,1.7]) and np.allclose(np.round(sdD,1), [-1.9,-3.2,-1.8]))
pr = np.poly1d(co); r2 = 1 - ((hh-pr(tt))**2).sum()/((hh-hh.mean())**2).sum()
print("D R2 ~0.9996", abs(r2 - 0.9996) < 0.0001)
hr = -4.86*t**2 + 19.95*t + 1.47
tv = 19.95/(2*4.86); print("D peak t~2.05 h~21.9", abs(tv-2.05) < 0.005, abs(float(hr.subs(t,tv)) - 21.9) < 0.06)
print("D h(1)=16.56", abs(float(hr.subs(t,1)) - 16.56) < 1e-9)

# Practice
# (a)
ha = -16*t**2 + 64*t + 5
print("(a)", vertex(ha, t) == (2, 69))
# (b)
rb = [N(r) for r in solve(ha, t)]
print("(b) ~4.08", any(abs(r-4.08) < 0.005 for r in rb), "sqrt4416~66.45", abs(float(sqrt(4416)) - 66.45) < 0.005, "neg ~-0.08", any(abs(r+0.08)<0.005 for r in rb))
# (c)
A = x*(60 - 2*x)
print("(c)", vertex(A, x) == (15, 450), "x=10 -> 400", A.subs(x,10) == 400)
# (d)
sales = 500 - 25*((p - 2)/Rational(1,4))
Rd = p*sales
print("(d) sales 700-100p", simplify(sales - (700 - 100*p)) == 0, "vertex", vertex(Rd, p) == (Rational(7,2), 1225), "350 tacos", sales.subs(p, Rational(7,2)) == 350, "checks", Rd.subs(p,2) == 1000 and Rd.subs(p,3) == 1200)
# (e)
X = [1,2,3,4,5]; Y = [3,8,17,30,47]
fd = [Y[i+1]-Y[i] for i in range(4)]; sd = [fd[i+1]-fd[i] for i in range(3)]
print("(e) diffs", fd == [5,9,13,17] and sd == [4,4,4])
ae = Rational(4, 2)
sol = solve([Eq(ae*1 + b + c, 3), Eq(ae*4 + 2*b + c, 8)], [b,c])
ye = ae*x**2 + sol[b]*x + sol[c]
print("(e) model", simplify(ye - (2*x**2 - x + 2)) == 0, "fits all", all(ye.subs(x,X[i]) == Y[i] for i in range(5)))
# (f)
ss = np.array([30,40,50,60,70]); MM = np.array([24.1,28.3,30.2,29.8,27.4])
cf = np.polyfit(ss, MM, 2)
print("(f) QuadReg", np.allclose([round(cf[0],4), round(cf[1],3), round(cf[2],2)], [-0.0111, 1.188, -1.55]))
r2f = 1 - ((MM-np.poly1d(cf)(ss))**2).sum()/((MM-MM.mean())**2).sum(); print("(f) R2", abs(r2f-0.9996) < 0.0001)
Mf = -0.0111*s**2 + 1.188*s - 1.55
print("(f) M(45)~29.4", abs(float(Mf.subs(s,45)) - 29.4) < 0.05)
sv = 1.188/(2*0.0111); print("(f) vertex s~53.5", abs(sv-53.5) < 0.05, "M~30.2", abs(float(Mf.subs(s,sv)) - 30.2) < 0.05)
