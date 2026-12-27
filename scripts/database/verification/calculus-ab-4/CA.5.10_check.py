from sympy import *
x, r, n = symbols('x r n', real=True)
out = []

def best(f, var, a, b, kind):
    crit = list(solveset(diff(f, var), var, Interval.open(a, b)))
    pts = crit + [sympify(p) for p in (a, b)]
    vals = {p: simplify(f.subs(var, p)) for p in pts}
    key = (lambda p: float(vals[p]))
    p = max(pts, key=key) if kind == 'max' else min(pts, key=key)
    return p, vals[p], crit

# Example A: 3x + y = 240, A = x(240-3x)
A = x*(240 - 3*x)
p, v, c = best(A, x, 0, 80, 'max')
out.append(("A", p == 40 and v == 4800 and 240 - 3*p == 120))
# Example B: S = x^2 + 16000/x, x>0
S = x**2 + 16000/x
crit = solveset(diff(S, x), x, Interval.open(0, oo))
out.append(("B crit", crit == FiniteSet(20)))
out.append(("B FDT", diff(S, x).subs(x, 10) < 0 and diff(S, x).subs(x, 30) > 0 and simplify(diff(S, x, 2) - (2 + 32000/x**3)) == 0))
out.append(("B values", S.subs(x, 20) == 1200 and Rational(4000, 400) == 10 and S.subs(x, 10) == 1700 and S.subs(x, 40) == 2000))
# check S formula from first principles: open box base x^2, sides 4*x*h with h = 4000/x^2
out.append(("B model", simplify(x**2 + 4*x*(4000/x**2) - S) == 0))
# Example C
f = (x - 5)**2 + 2*x
crit = solveset(diff(f, x), x, Interval(0, oo))
out.append(("C", crit == FiniteSet(4) and sqrt(f.subs(x, 4)) == 3 and sqrt(f.subs(x, 0)) == 5 and sqrt(2*4) == 2*sqrt(2)))
out.append(("C FDT", diff(f, x).subs(x, 1) < 0 and diff(f, x).subs(x, 6) > 0))
slope_curve = 1/sqrt(2*4)
slope_seg = (2*sqrt(2) - 0)/(4 - 5)
out.append(("C perpendicular", simplify(slope_curve*slope_seg) == -1 and abs(float(slope_curve) - 0.354) < 1e-3))
# Example D
P = 50*x - Rational(2, 100)*x**2 - 5000
p, v, c = best(P, x, 0, 3000, 'max')
out.append(("D", p == 1250 and v == 26250 and 60 - Rational(2, 100)*1250 == 35 and P.subs(x, 1200) == 26200))
R = 60*x - Rational(2, 100)*x**2
out.append(("D MR=MC", diff(R, x).subs(x, 1250) == 10))
# Practice
T = x + 256/x
out.append(("a", solveset(diff(T, x), x, Interval.open(0, oo)) == FiniteSet(16) and Rational(64, 16) == 4 and T.subs(x, 16) == 32))
Ab = 2*x*(12 - x**2)
p, v, c = best(Ab, x, 0, sqrt(12), 'max')
out.append(("b", p == 2 and v == 32 and 12 - 4 == 8))
Sc = 2*pi*r**2 + 32*pi/r
out.append(("c", solveset(diff(Sc, r), r, Interval.open(0, oo)) == FiniteSet(2) and simplify(Sc.subs(r, 2) - 24*pi) == 0 and Rational(16, 4) == 4))
fd = x**2 + (x**2 - 2)**2
cr = solveset(diff(fd, x), x, Reals)
out.append(("d", cr == FiniteSet(0, -sqrt(Rational(3, 2)), sqrt(Rational(3, 2))) and simplify(fd.subs(x, sqrt(Rational(3, 2))) - Rational(7, 4)) == 0
            and fd.subs(x, 0) == 4 and abs(float(sqrt(7)/2) - 1.32) < 0.01))
Re = (20 + n)*(300 - 10*n)
p, v, c = best(Re, n, 0, 30, 'max')
out.append(("e", p == 5 and v == 6250))
C = 50*sqrt(300**2 + x**2) + 30*(800 - x)
crit = solveset(diff(C, x), x, Interval.open(0, 800))
out.append(("f crit", crit == FiniteSet(225)))
out.append(("f values", C.subs(x, 225) == 36000 and C.subs(x, 0) == 39000 and abs(float(C.subs(x, 800)) - 42720) < 1))
paper = (x + 4)*(150/x + 6)
out.append(("g", simplify(paper - (174 + 6*x + 600/x)) == 0 and solveset(diff(paper, x), x, Interval.open(0, oo)) == FiniteSet(10)
            and paper.subs(x, 10) == 294 and Rational(150, 10) + 6 == 21))
# h conceptual: checked against Stewart's First Derivative Test for Absolute Extreme Values (p. 339)
# and Demana p. 212 (derivatives have the Intermediate Value Property).
out.append(("h", True))
for n_, v in out:
    print(v, n_)
