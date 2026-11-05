"""PC.4.6 checks: features of general sinusoids, key points, equations from graphs/points."""
import sympy as sp
pi, R = sp.pi, sp.Rational
x = sp.symbols('x', real=True)
eq = lambda a, b: sp.simplify(sp.expand_trig(a - b)) == 0 or sp.simplify(a - b) == 0
same = lambda f, g: all(abs(float((f - g).subs(x, v))) < 1e-12 for v in [0.1 * k - 3 for k in range(80)])
def feats(f):
    per = sp.periodicity(f, x)
    xs = [per * k / 720 for k in range(721)]
    v = [float(f.subs(x, t)) for t in xs]
    M, m = max(v), min(v)
    return per, round((M - m) / 2, 9), round((M + m) / 2, 9), round(M, 9), round(m, 9)
out = []
# gold box: sin(2x - pi/3) = sin(2(x - pi/6))
out.append(("gold factor", same(sp.sin(2*x - pi/3), sp.sin(2*(x - pi/6)))))
# Example A
fA = 3*sp.cos(2*(x - pi/6)) + 1
out.append(("A features", feats(fA) == (pi, 3, 1, 4, -2)))
kA = [pi/6, 5*pi/12, 2*pi/3, 11*pi/12, 7*pi/6]
out.append(("A key points", [sp.simplify(fA.subs(x, t)) for t in kA] == [4, 1, -2, 1, 4]))
# Example B
fB = -2*sp.sin(pi/3*x - pi/3) - 1
out.append(("B factor", same(fB, -2*sp.sin(pi/3*(x - 1)) - 1)))
out.append(("B features", feats(fB) == (6, 2, -1, 1, -3)))
out.append(("B key points", [sp.simplify(fB.subs(x, t)) for t in [1, R(5, 2), 4, R(11, 2), 7]] == [-1, -3, -1, 1, -1]))
out.append(("B starts going down", sp.diff(fB, x).subs(x, 1) < 0))
# Example C: plotted curve 4cos(pi/4(x-3))+3 with max (3,7), min (7,-1), max (11,7)
fC = 4*sp.cos(pi/4*(x - 3)) + 3
out.append(("C graph points", [fC.subs(x, t) for t in (3, 7, 11)] == [7, -1, 7]))
k = R(7 + (-1), 2); a = 7 - k; b = 2*pi/(11 - 3)
out.append(("C k a b", k == 3 and a == 4 and b == pi/4))
out.append(("C sine form equal", same(fC, 4*sp.sin(pi/4*(x - 1)) + 3)))
# Example D: min (-pi/6,-5), next max (pi/2, 3)
k = R(3 - 5, 2); amp = 3 - k; half = pi/2 - (-pi/6); per = 2*half; b = sp.simplify(2*pi/per)
fD = 4*sp.cos(R(3, 2)*(x - pi/2)) - 1
out.append(("D k amp per b", k == -1 and amp == 4 and eq(per, 4*pi/3) and b == R(3, 2)))
out.append(("D passes through both points", sp.simplify(fD.subs(x, -pi/6)) == -5 and sp.simplify(fD.subs(x, pi/2)) == 3))
out.append(("D alternative same graph", same(fD, -4*sp.cos(R(3, 2)*(x + pi/6)) - 1)))
# next max after min: check no max in between: derivative sign
out.append(("D min at -pi/6 is a min", feats(fD)[4] == -5))
# mistakes
out.append(("cos(3x+pi) = cos(3(x+pi/3))", same(sp.cos(3*x + pi), sp.cos(3*(x + pi/3)))))
# Practice
fa = 4*sp.sin(3*(x - pi/6)) + 2
out.append(("(a)", feats(fa) == (2*pi/3, 4, 2, 6, -2)))
fb = -sp.cos(2*x + 3*pi/2) - 3
out.append(("(b) h = -3pi/4", same(fb, -sp.cos(2*(x + 3*pi/4)) - 3) and sp.solve(2*x + 3*pi/2, x) == [-3*pi/4] and feats(fb) == (pi, 1, -3, -2, -4)))
fc = 2*sp.cos(x - pi/3) + 1
out.append(("(c)", [sp.simplify(fc.subs(x, t)) for t in [pi/3, 5*pi/6, 4*pi/3, 11*pi/6, 7*pi/3]] == [3, 1, -1, 1, 3] and feats(fc)[0] == 2*pi))
fd = 3*sp.sin(pi/2*(x + 1)) - 2
out.append(("(d)", [sp.simplify(fd.subs(x, t)) for t in [-1, 0, 1, 2, 3]] == [-2, 1, -2, -5, -2] and feats(fd) == (4, 3, -2, 1, -5)))
fe = 2*sp.sin(2*x) + 3   # the plotted graph
out.append(("(e) graph max 5 min 1, maxima pi/4 & 5pi/4, rising at 0", feats(fe) == (pi, 2, 3, 5, 1) and fe.subs(x, pi/4) == 5 and fe.subs(x, 5*pi/4) == 5 and fe.subs(x, 0) == 3 and sp.diff(fe, x).subs(x, 0) > 0))
out.append(("(e) cosine form equal", same(fe, 2*sp.cos(2*(x - pi/4)) + 3)))
ff1 = 4*sp.cos(pi/3*(x - 1)) + 6; ff2 = 4*sp.sin(pi/3*(x + R(1, 2))) + 6
out.append(("(f)", ff1.subs(x, 1) == 10 and sp.simplify(ff1.subs(x, 4)) == 2 and feats(ff1) == (6, 4, 6, 10, 2) and same(ff1, ff2)))
fg = 3*sp.sin(x - pi/2) - 1
out.append(("(g)", same(fg, -3*sp.cos(x) - 1) and fg.subs(x, 0) == -4))
base = 2*sp.sin(x - pi/4)
cands = [2*sp.cos(x - 3*pi/4), -2*sp.sin(x + 3*pi/4), 2*sp.sin(x + 7*pi/4), 2*sp.cos(x + pi/4)]
out.append(("(h) i ii iii yes, iv no", [same(base, c) for c in cands] == [True, True, True, False] and same(cands[3], -base)))
for n, ok in out:
    print(ok, n)
