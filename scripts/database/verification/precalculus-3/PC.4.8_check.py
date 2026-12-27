"""PC.4.8 checks: tangent/cotangent periods, asymptotes, zeros, key points, slopes."""
import sympy as sp
pi, R, sqrt = sp.pi, sp.Rational, sp.sqrt
x = sp.symbols('x', real=True)
eq = lambda a, b: sp.simplify(a - b) == 0
out = []
def asym_tan(b, h):  # consecutive asymptotes of tan(b(x-h)) around h
    return (h - pi/(2*b), h + pi/(2*b))
# key facts
out.append(("tan period pi, cot period pi", sp.periodicity(sp.tan(x), x) == pi and sp.periodicity(sp.cot(x), x) == pi))
out.append(("tan increasing, cot decreasing", sp.simplify(sp.diff(sp.tan(x), x) - (1 + sp.tan(x)**2)) == 0 and sp.simplify(sp.diff(sp.cot(x), x) + 1 + sp.cot(x)**2) == 0))
out.append(("tan quarter points -1, 1; cot 1, -1", sp.tan(-pi/4) == -1 and sp.tan(pi/4) == 1 and sp.cot(pi/4) == 1 and sp.cot(3*pi/4) == -1))
out.append(("tan(t+pi)=tan t", eq(sp.tan(x + pi), sp.tan(x))))
out.append(("gold tan 2x period pi/2", sp.periodicity(sp.tan(2*x), x) == pi/2))
# Example A
P = (sp.cos(2*pi/3), sp.sin(2*pi/3))
out.append(("A(i) slope -sqrt3", eq(P[1]/P[0], -sqrt(3)) and eq(sp.tan(2*pi/3), -sqrt(3))))
out.append(("A(ii) tan -3/4 cot -4/3", R(3, -4) == R(-3, 4) and R(-4, 3) == 1/R(-3, 4)))
out.append(("A(iii) tan 5pi/3 = tan 2pi/3 = -sqrt3", eq(sp.tan(5*pi/3), sp.tan(2*pi/3))))
# Example B
fB = R(1, 2)*sp.tan(pi*x/4)
out.append(("B period 4, asymptotes +-2", sp.periodicity(fB, x) == 4 and asym_tan(pi/4, 0) == (-2, 2)))
out.append(("B key points", [fB.subs(x, v) for v in (-1, 0, 1, 3, 4, 5)] == [-R(1, 2), 0, R(1, 2), -R(1, 2), 0, R(1, 2)]))
# Example C
fC = -sp.tan(x - pi/4) + 1
out.append(("C asymptotes", asym_tan(1, pi/4) == (-pi/4, 3*pi/4)))
out.append(("C points (0,2) (pi/4,1) (pi/2,0)", [sp.simplify(fC.subs(x, v)) for v in (0, pi/4, pi/2)] == [2, 1, 0]))
out.append(("C decreasing", sp.simplify(sp.diff(fC, x)).subs(x, pi/4) < 0))
# Example D
fD = 2*sp.cot(3*x)
out.append(("D period pi/3, asymptotes 0, pi/3", sp.periodicity(fD, x) == pi/3 and fD.subs(x, 0) is sp.zoo and fD.subs(x, pi/3) is sp.zoo))
out.append(("D zero pi/6, (pi/12,2), (pi/4,-2)", fD.subs(x, pi/6) == 0 and fD.subs(x, pi/12) == 2 and fD.subs(x, pi/4) == -2))
# Practice (a)
out.append(("(a) tan3x", sp.periodicity(sp.tan(3*x), x) == pi/3 and all(sp.tan(3*(pi/6 + n*pi/3)) is sp.zoo for n in range(-2, 3)) and all(sp.tan(3*n*pi/3) == 0 for n in range(-2, 3))))
out.append(("(a) cot x/2", sp.periodicity(sp.cot(x/2), x) == 2*pi and all(sp.cot(n*pi) is sp.zoo for n in range(-2, 3)) and all(sp.cot((pi + 2*n*pi)/2) == 0 for n in range(-2, 3))))
out.append(("(a) 4tan pi x", sp.periodicity(4*sp.tan(pi*x), x) == 1 and all(sp.tan(pi*(R(1, 2) + n)) is sp.zoo for n in range(-2, 3)) and all(sp.tan(pi*n) == 0 for n in range(-2, 3))))
fb = 2*sp.tan(x + pi/6) - 1
out.append(("(b)", asym_tan(1, -pi/6) == (-2*pi/3, pi/3) and fb.subs(x, -pi/6) == -1 and sp.simplify(fb.subs(x, -5*pi/12)) == -3 and sp.simplify(fb.subs(x, pi/12)) == 1))
fc = -3*sp.tan(x/2)
out.append(("(c)", sp.periodicity(fc, x) == 2*pi and asym_tan(R(1, 2), 0) == (-pi, pi) and [sp.simplify(fc.subs(x, v)) for v in (-pi/2, 0, pi/2, 3*pi/2, 2*pi, 5*pi/2)] == [3, 0, -3, 3, 0, -3]))
fd = sp.cot(2*(x - pi/4))
asy = [v for v in [n*pi/4 for n in range(0, 5)] if fd.subs(x, v) is sp.zoo]
zer = [v for v in [n*pi/4 for n in range(0, 5)] if fd.subs(x, v) == 0]
out.append(("(d) asymptotes pi/4,3pi/4 zeros 0,pi/2,pi", asy == [pi/4, 3*pi/4] and zer == [0, pi/2, pi]))
out.append(("(e)", eq(sp.tan(5*pi/6), -sqrt(3)/3) and R(-5, -2) == R(5, 2)))
ff = 2*sp.tan(x/3)
out.append(("(f) graph: asymptotes +-3pi/2, (3pi/4, 2)", ff.subs(x, 3*pi/2) is sp.zoo and ff.subs(x, -3*pi/2) is sp.zoo and sp.simplify(ff.subs(x, 3*pi/4)) == 2 and sp.periodicity(ff, x) == 3*pi))
d2 = sp.diff(sp.tan(x), x, 2)
out.append(("(g) tan cd (-pi/2,0) cu (0,pi/2); cot decreasing", all(d2.subs(x, v) < 0 for v in (-1.5, -0.5, -0.01)) and all(d2.subs(x, v) > 0 for v in (0.01, 0.5, 1.5)) and all(sp.diff(sp.cot(x), x).subs(x, v) < 0 for v in (0.3, 1.5, 3, 4, 6))))
t = sp.symbols('t')
dh = 2*sp.tan(pi*t/10)
out.append(("(h) d(2.5)=2, d(10/3)=2sqrt3~3.46, asymptote t=5", dh.subs(t, R(5, 2)) == 2 and eq(dh.subs(t, R(10, 3)), 2*sqrt(3)) and round(float(2*sqrt(3)), 2) == 3.46 and dh.subs(t, 5) is sp.zoo))
for n, ok in out:
    print(ok, n)
