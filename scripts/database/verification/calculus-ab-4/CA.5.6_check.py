from sympy import *
x, t = symbols('x t', real=True)
out = []

def chart(e, cuts, lo=None, hi=None, var=x):
    pts = [lo if lo is not None else cuts[0] - 5] + list(cuts) + [hi if hi is not None else cuts[-1] + 5]
    return ''.join('+' if float(e.subs(var, (a + b) / 2)) > 0 else '-' for a, b in zip(pts[:-1], pts[1:]))

# Example A
f = x**4 - 6*x**3 + 12*x**2
f2 = diff(f, x, 2)
out.append(("A f''", expand(f2 - 12*(x - 1)*(x - 2)) == 0))
out.append(("A tests", [f2.subs(x, v) for v in (0, Rational(3, 2), 3)] == [24, -3, 24]))
out.append(("A chart", chart(f2, [1, 2]) == '+-+'))
out.append(("A points", f.subs(x, 1) == 7 and f.subs(x, 2) == 16))
# Example B
xp = symbols('xp', positive=True)
g2 = diff(xp**Rational(5, 3), xp, 2)
out.append(("B g''", simplify(g2 - Rational(10, 9)*xp**Rational(-1, 3)) == 0))
# for negative x, real g(x) = -(-x)^(5/3); g'' = 10/9 * x^(-1/3) (negative). numeric check
cr = lambda v: -abs(v)**(1/3) if v < 0 else v**(1/3)
gnum = lambda v: cr(v)**5
d2 = lambda F, v, h=1e-4: (F(v + h) - 2*F(v) + F(v - h)) / h**2
out.append(("B g'' signs", d2(gnum, -1) < 0 and d2(gnum, 1) > 0 and abs(d2(gnum, 1) - 10/9) < 1e-4))
h = (x - 1)**4 + 2*x
h2 = diff(h, x, 2)
out.append(("B h''", expand(h2 - 12*(x - 1)**2) == 0 and h2.subs(x, 0) == 12 and h2.subs(x, 2) == 12))
# Example C
fc = (x + 1)*exp(-x)
c2 = diff(fc, x, 2)
out.append(("C f'", simplify(diff(fc, x) + x*exp(-x)) == 0))
out.append(("C f''", simplify(c2 - (x - 1)*exp(-x)) == 0 and c2.subs(x, 0) == -1 and simplify(c2.subs(x, 2) - exp(-2)) == 0))
out.append(("C point", abs(float(fc.subs(x, 1)) - 0.736) < 1e-3))
# Example D: f' = x^3/6 - x^2/2 - 1.5x
fpD = x**3/6 - x**2/2 - Rational(3, 2)*x
out.append(("D turning pts", solveset(diff(fpD, x), x, Reals) == FiniteSet(-1, 3)))
out.append(("D values", abs(float(fpD.subs(x, -1)) - 0.833) < 1e-3 and fpD.subs(x, 3) == Rational(-9, 2)))
out.append(("D f' inc/dec", chart(diff(fpD, x), [-1, 3], lo=-3, hi=5) == '+-+'))
zs = sorted(float(z) for z in solveset(fpD, x, Reals))
out.append(("D zeros", abs(zs[0] + 1.854) < 1e-3 and zs[1] == 0 and abs(zs[2] - 4.854) < 1e-3))
# Practice
fa = x**3 - 6*x**2 + 5*x
out.append(("a", chart(diff(fa, x, 2), [2]) == '-+' and fa.subs(x, 2) == -6))
fb = x**4 - 2*x**3 - 12*x**2 + 1
out.append(("b", chart(diff(fb, x, 2), [-1, 2]) == '+-+' and fb.subs(x, -1) == -8 and fb.subs(x, 2) == -47))
fcc = x**4 - 4*x**3 + 6*x**2
out.append(("c", expand(diff(fcc, x, 2) - 12*(x - 1)**2) == 0))
fd = 12/(x**2 + 3)
out.append(("d", simplify(diff(fd, x, 2) - 72*(x**2 - 1)/(x**2 + 3)**3) == 0 and chart(diff(fd, x, 2), [-1, 1]) == '+-+' and fd.subs(x, 1) == 3))
fe = x + 2*cos(x)
out.append(("e", solveset(diff(fe, x, 2), x, Interval.open(0, 2*pi)) == FiniteSet(pi/2, 3*pi/2)
            and chart(diff(fe, x, 2), [float(pi/2), float(3*pi/2)], lo=0, hi=float(2*pi)) == '-+-'
            and fe.subs(x, pi/2) == pi/2 and fe.subs(x, 3*pi/2) == 3*pi/2))
ff = xp**Rational(5, 3) - 5*xp**Rational(2, 3)
out.append(("f f'' form", simplify(diff(ff, xp, 2) - 10*(xp + 1)/(9*xp**Rational(4, 3))) == 0))
fnum = lambda v: cr(v)**2*(v - 5)
out.append(("f signs", d2(fnum, -2) < 0 and d2(fnum, -0.5) > 0 and d2(fnum, 1) > 0 and abs(fnum(-1) + 6) < 1e-12))
# g: piecewise f'
def fpg(v):
    if v <= -1: return v + 4
    if v <= 2: return -(4/3)*(v + 1) + 3
    return 1.5*(v - 2) - 1
out.append(("g continuity", fpg(-1) == 3 and abs(fpg(2) + 1) < 1e-12 and fpg(4) == 2 and fpg(-3) == 1))
out.append(("g inc/dec", fpg(-2) < fpg(-1.5) and fpg(0) > fpg(1) and fpg(3) < fpg(3.5)))
# h
N = 1000/(1 + 9*exp(-t))
N2 = diff(N, t, 2)
out.append(("h inflection", solveset(simplify(N2), t, Reals) == FiniteSet(log(9))))
out.append(("h sign change", N2.subs(t, 1) > 0 and N2.subs(t, 3) < 0 and simplify(N.subs(t, log(9))) == 500))
u = symbols('u', positive=True)
Nu2 = 1000*u*(u - 1)/(1 + u)**3
out.append(("h formula", simplify(N2 - Nu2.subs(u, 9*exp(-t))) == 0))
for n, v in out:
    print(v, n)
