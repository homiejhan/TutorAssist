from sympy import *
x, t = symbols('x t', real=True)
out = []

def signs(fp, cuts, lo=None, hi=None):
    """sign of fp on each piece between sorted cuts (numeric test at midpoints)."""
    pts = [lo if lo is not None else cuts[0] - 10] + cuts + [hi if hi is not None else cuts[-1] + 10]
    res = []
    for a, b in zip(pts[:-1], pts[1:]):
        m = (a + b) / 2
        res.append('+' if float(fp.subs(x, m)) > 0 else '-')
    return ''.join(res)

# Example A
f = x**3 - 3*x**2 - 9*x + 4
fp = diff(f, x)
out.append(("A factor", expand(3*(x - 3)*(x + 1) - fp) == 0))
out.append(("A test values", [fp.subs(x, v) for v in (-2, 0, 4)] == [15, -9, 15]))
out.append(("A signs", signs(fp, [-1, 3]) == '+-+'))
out.append(("A f(-1)=9 f(3)=-23", f.subs(x, -1) == 9 and f.subs(x, 3) == -23))
# Example B
g = (x**2 + 3)/(x - 1)
gp = together(diff(g, x))
out.append(("B g'", simplify(gp - (x - 3)*(x + 1)/(x - 1)**2) == 0))
out.append(("B signs", signs(gp, [-1, 1, 3]) == '+--+'))
out.append(("B g(0)=-3 g(2)=7", g.subs(x, 0) == -3 and g.subs(x, 2) == 7))
# Example C
h = x**2*exp(-x/2)
hp = diff(h, x)
out.append(("C h'", simplify(hp - x*(4 - x)*exp(-x/2)/2) == 0))
out.append(("C signs", signs(hp, [0, 4]) == '-+-' and hp.subs(x, 1) > 0 and hp.subs(x, 5) < 0))
# Example D
fpD = (x + 2)*(x - 1)**2
out.append(("D signs", signs(fpD, [-2, 1]) == '-++'))
out.append(("D tests", fpD.subs(x, 0) == 2 and fpD.subs(x, 2) == 4 and fpD.subs(x, -3) == -16))
# mistakes: 1/x
out.append(("1/x", (1/x).subs(x, -1) == -1 and (1/x).subs(x, 1) == 1))
# Practice
fa = diff(2*x**3 - 3*x**2 - 36*x, x)
out.append(("a", expand(fa - 6*(x - 3)*(x + 2)) == 0 and signs(fa, [-2, 3]) == '+-+' and fa.subs(x, 0) == -36))
fb = diff(x**4 - 8*x**2, x)
out.append(("b", expand(fb - 4*x*(x - 2)*(x + 2)) == 0 and signs(fb, [-2, 0, 2]) == '-+-+' and fb.subs(x, 1) == -12))
fc = diff(x + 4/x, x)
out.append(("c", simplify(fc - (x - 2)*(x + 2)/x**2) == 0 and signs(fc, [-2, 0, 2]) == '+--+' and fc.subs(x, 1) == -3))
fd = diff(x*log(x), x)
out.append(("d", solve(fd, x) == [exp(-1)] and signs(fd, [float(exp(-1))], lo=0.0001) == '-+'))
fe = diff(x - 2*cos(x), x)
out.append(("e zeros", solveset(fe, x, Interval.open(0, 2*pi)) == FiniteSet(7*pi/6, 11*pi/6)))
out.append(("e signs", signs(fe, [float(7*pi/6), float(11*pi/6)], lo=0, hi=float(2*pi)) == '+-+' and fe.subs(x, pi/2) == 3 and fe.subs(x, 3*pi/2) == -1 and fe.subs(x, 6.2) > 0))
ff = (x - 1)**2*(x + 3)*(x - 4)
out.append(("f", signs(ff, [-3, 1, 4]) == '+--+' and ff.subs(x, 0) == -12))
xp = symbols('xp', positive=True)
fg = diff(sqrt(xp)*(6 - xp), xp)
out.append(("g", simplify(fg - 3*(2 - xp)/(2*sqrt(xp))) == 0 and fg.subs(xp, 1) == Rational(3, 2) and fg.subs(xp, 4) == Rational(-3, 2)))
A = 12*t*exp(-t/3)
Ap = diff(A, t)
out.append(("h", simplify(Ap - 4*exp(-t/3)*(3 - t)) == 0 and Ap.subs(t, 1) > 0 and Ap.subs(t, 5) < 0))
for n, v in out:
    print(v, n)
