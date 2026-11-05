from sympy import *
x, t = symbols('x t', real=True)
out = []

def sgn(e, v):
    val = float(e.subs(x, v)) if not callable(e) else e(v)
    return '+' if val > 0 else '-'

def chart(fp, cuts, lo=None, hi=None):
    pts = [lo if lo is not None else cuts[0] - 5] + list(cuts) + [hi if hi is not None else cuts[-1] + 5]
    return ''.join(sgn(fp, (a + b) / 2) for a, b in zip(pts[:-1], pts[1:]))

# Example A
f = x**4 + 4*x**3 - 5
fp = diff(f, x)
out.append(("A f'", expand(fp - 4*x**2*(x + 3)) == 0))
out.append(("A tests", [fp.subs(x, v) for v in (-4, -1, 1)] == [-64, 8, 16]))
out.append(("A chart", chart(fp, [-3, 0]) == '-++'))
out.append(("A f(-3)=-32", f.subs(x, -3) == -32))
out.append(("A neighbors", f.subs(x, Rational(-31, 10)) == Rational(-318119, 10000) and f.subs(x, Rational(-29, 10)) == Rational(-318279, 10000)))
# Example B: real cube roots
cr = lambda v: -abs(v)**(1/3) if v < 0 else v**(1/3)
fB = lambda v: 3*cr(v)**2 - 2*v
dB = lambda v: 2/cr(v) - 2
out.append(("B values", abs(fB(0)) < 1e-12 and abs(fB(1) - 1) < 1e-12))
out.append(("B tests", abs(dB(-1) + 4) < 1e-9 and abs(dB(1/8) - 2) < 1e-9 and abs(dB(8) + 1) < 1e-9))
out.append(("B chart", ''.join('+' if dB(v) > 0 else '-' for v in (-1, 0.5, 3)) == '-+-'))
xp = symbols('xp', positive=True)
out.append(("B f' form", simplify(diff(3*xp**Rational(2, 3) - 2*xp, xp) - 2*(1 - xp**Rational(1, 3))/xp**Rational(1, 3)) == 0))
# Example C
g = 2*cos(x) + x
gp = diff(g, x)
out.append(("C crit", solveset(gp, x, Interval.open(0, 2*pi)) == FiniteSet(pi/6, 5*pi/6)))
out.append(("C chart", chart(gp, [float(pi/6), float(5*pi/6)], lo=0, hi=float(2*pi)) == '+-+'))
out.append(("C values", abs(float(g.subs(x, pi/6)) - 2.256) < 1e-3 and abs(float(g.subs(x, 5*pi/6)) - 0.886) < 1e-3))
# Example D: piecewise f'
def fpD(v):
    if v <= -2: return 2*v + 6
    if v <= 1: return -v
    if v <= 2: return v - 2
    if v <= 3: return -2*(v - 2)
    return 2*v - 8
out.append(("D continuity", fpD(-2) == 2 and fpD(1) == -1 and fpD(2) == 0 and fpD(3) == -2))
zeros = [z for z in [-3, 0, 2, 4] if fpD(z) == 0]
out.append(("D zeros", zeros == [-3, 0, 2, 4]))
pat = [('+' if fpD(z - 0.1) > 0 else '-') + ('+' if fpD(z + 0.1) > 0 else '-') for z in zeros]
out.append(("D signs", pat == ['-+', '+-', '--', '-+']))
# gold box 1/x^2
out.append(("gold", chart(diff(1/x**2, x), [0]) == '+-'))
# Practice
fa = x**3 - 6*x**2 + 9*x + 1
out.append(("a", chart(diff(fa, x), [1, 3]) == '+-+' and fa.subs(x, 1) == 5 and fa.subs(x, 3) == 1))
fb = x**5 - 5*x**4
out.append(("b", chart(diff(fb, x), [0, 4]) == '+-+' and fb.subs(x, 4) == -256))
fc = x + 1/x
out.append(("c", chart(diff(fc, x), [-1, 0, 1]) == '+--+' and fc.subs(x, -1) == -2 and fc.subs(x, 1) == 2))
fd = lambda v: cr(v)*(v - 4)
dd = lambda v: (fd(v + 1e-6) - fd(v - 1e-6)) / 2e-6
out.append(("d", ''.join('+' if dd(v) > 0 else '-' for v in (-1, 0.5, 2)) == '--+' and abs(fd(1) + 3) < 1e-12))
out.append(("d f' form", simplify(diff(xp**Rational(4, 3) - 4*xp**Rational(1, 3), xp) - 4*(xp - 1)/(3*xp**Rational(2, 3))) == 0))
fe = x*exp(-x**2)
out.append(("e", solveset(diff(fe, x), x, Reals) == FiniteSet(-sqrt(2)/2, sqrt(2)/2) and chart(diff(fe, x), [-0.7071, 0.7071]) == '-+-'
            and abs(float(fe.subs(x, 1/sqrt(2))) - 0.429) < 1e-3))
ff = sin(x)**2
out.append(("f", solveset(diff(ff, x), x, Interval.open(0, 2*pi)) == FiniteSet(pi/2, pi, 3*pi/2)
            and chart(diff(ff, x), [float(pi/2), float(pi), float(3*pi/2)], lo=0, hi=float(2*pi)) == '+-+-'))
def fpg(v):
    if v <= -1: return -2*v - 4
    if v <= 1: return v - 1
    if v <= 3: return -(v - 1)/2
    return 2*v - 7
out.append(("g continuity", fpg(-1) == -2 and fpg(1) == 0 and fpg(3) == -1))
out.append(("g signs", [fpg(-2) == 0, fpg(3.5) == 0] == [True, True] and
            [(fpg(z - .1) > 0, fpg(z + .1) > 0) for z in (-2, 1, 3.5)] == [(True, False), (False, False), (False, True)]))
Tp = (t - 2)*(8 - t)*exp(-t/4)
out.append(("h", [Tp.subs(t, v) > 0 for v in (1, 5, 10)] == [False, True, False]))
for n, v in out:
    print(v, n)
print(abs(float(g.subs(x, 0.4)) - 2.242) < 1e-3 and abs(float(g.subs(x, 0.65)) - 2.242) < 1e-3 and float(g.subs(x, 0.4)) < float(g.subs(x, pi/6)), "C neighbors")
