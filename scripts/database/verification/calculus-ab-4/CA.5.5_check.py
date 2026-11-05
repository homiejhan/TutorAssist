from sympy import *
x, t = symbols('x t', real=True)
out = []

def cand(f, a, b, var=x, extra=()):
    crit = solveset(diff(f, var), var, Interval.open(a, b))
    pts = sorted(set([a, b] + list(crit) + list(extra)), key=lambda v: float(v))
    vals = [simplify(f.subs(var, p)) for p in pts]
    mx = max(vals, key=lambda v: float(v)); mn = min(vals, key=lambda v: float(v))
    return pts, vals, mx, [p for p, v in zip(pts, vals) if simplify(v - mx) == 0], mn, [p for p, v in zip(pts, vals) if simplify(v - mn) == 0]

# Example A
pts, vals, mx, at_mx, mn, at_mn = cand(2*x**3 - 3*x**2 - 12*x + 1, -2, 3)
out.append(("A table", pts == [-2, -1, 2, 3] and vals == [-3, 8, -19, -8]))
out.append(("A ans", mx == 8 and at_mx == [-1] and mn == -19 and at_mn == [2]))
# Example B: f = x - 12 x^(1/3) on [-27, 64], real cube root
cr = lambda v: -abs(v)**(1/3) if v < 0 else v**(1/3)
fB = lambda v: v - 12*cr(v)
vals = [round(fB(v), 9) for v in (-27, -8, 0, 8, 64)]
out.append(("B values", vals == [9, 16, 0, -16, 16]))
grid = [-27 + 91*i/91000 for i in range(91001)]
gv = [fB(v) for v in grid]
out.append(("B grid max 16 min -16", abs(max(gv) - 16) < 1e-9 and abs(min(gv) + 16) < 1e-6))
xp = symbols('xp', positive=True)
out.append(("B crit (x>0)", solve(diff(xp - 12*xp**Rational(1, 3), xp), xp) == [8]))
out.append(("B f' form", simplify(diff(xp - 12*xp**Rational(1, 3), xp) - (xp**Rational(2, 3) - 4)/xp**Rational(2, 3)) == 0))
dB = lambda v, h=1e-6: (fB(v + h) - fB(v - h))/(2*h)
out.append(("B crit -8", abs(dB(-8)) < 1e-6))
# Example C
pts, vals, mx, at_mx, mn, at_mn = cand(sqrt(3)*sin(x) + cos(x), 0, pi)
out.append(("C", mx == 2 and at_mx == [pi/3] and mn == -1 and at_mn == [pi]))
out.append(("C identity", simplify(sqrt(3)*sin(x) + cos(x) - 2*sin(x + pi/6)) == 0))
out.append(("C dropped root", simplify(tan(4*pi/3) - sqrt(3)) == 0))
# Example D
C = 5*t/(t**2 + 4)
pts, vals, mx, at_mx, mn, at_mn = cand(C, 0, 6, var=t)
out.append(("D", pts == [0, 2, 6] and vals == [0, Rational(5, 4), Rational(3, 4)] and at_mx == [2] and at_mn == [0]))
out.append(("D C'", simplify(diff(C, t) - 5*(4 - t**2)/(t**2 + 4)**2) == 0))
out.append(("D neighbors", C.subs(t, 1) == 1 and C.subs(t, 3) == Rational(15, 13)))
# Practice
pts, vals, mx, at_mx, mn, at_mn = cand(x**3 - 27*x + 4, -4, 5)
out.append(("a", vals == [48, 58, -50, -6] and mx == 58 and at_mx == [-3] and mn == -50 and at_mn == [3]))
pts, vals, mx, at_mx, mn, at_mn = cand(x**4 - 8*x**2 + 1, -3, 1)
out.append(("b", pts == [-3, -2, 0, 1] and vals == [10, -15, 1, -6] and at_mx == [-3] and at_mn == [-2]))
fc5 = (x**2 - 4)/(x**2 + 4)
pts, vals, mx, at_mx, mn, at_mn = cand(fc5, -1, 3)
out.append(("c", vals == [Rational(-3, 5), -1, Rational(5, 13)] and at_mx == [3] and at_mn == [0] and simplify(diff(fc5, x) - 16*x/(x**2 + 4)**2) == 0))
fd = lambda v: 3*cr(v)**2 - v
out.append(("d values", [round(fd(v), 9) for v in (-1, 0, 8, 27)] == [4, 0, 4, 0]))
grid = [-1 + 28*i/28000 for i in range(28001)]
gv = [fd(v) for v in grid]
out.append(("d grid", abs(max(gv) - 4) < 1e-9 and abs(min(gv)) < 1e-9))
out.append(("d crit", solve(diff(3*xp**Rational(2, 3) - xp, xp), xp) == [8]))
pts, vals, mx, at_mx, mn, at_mn = cand(x - 2*log(x), 1, exp(2))
out.append(("e", at_mx == [exp(2)] and simplify(mx - (exp(2) - 4)) == 0 and at_mn == [2] and simplify(mn - (2 - 2*log(2))) == 0))
pts, vals, mx, at_mx, mn, at_mn = cand(2*sin(x) + cos(2*x), 0, pi)
out.append(("f", mx == Rational(3, 2) and at_mx == [pi/6, 5*pi/6] and mn == 1 and at_mn == [0, pi/2, pi]))
out.append(("g", limit(1/(x - 1), x, 1, '+') == oo))
pts, vals, mx, at_mx, mn, at_mn = cand(2*t**3 - 21*t**2 + 60*t + 5, 0, 6, var=t)
out.append(("h", vals == [5, 57, 30, 41] and at_mx == [2] and at_mn == [0]))
for n, v in out:
    print(v, n)
