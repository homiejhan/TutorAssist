"""PC.4.9 checks: secant/cosecant asymptotes, local extrema, ranges, values."""
import math
import sympy as sp
pi, R, sqrt = sp.pi, sp.Rational, sp.sqrt
x = sp.symbols('x', real=True)
eq = lambda a, b: sp.simplify(a - b) == 0
out = []
def local_ext(f, lo, hi, n=4000):
    """numeric local minima/maxima of f on (lo, hi), skipping asymptotes"""
    g = sp.lambdify(x, f, 'math')
    xs = [lo + (hi - lo) * i / n for i in range(1, n)]
    ys = []
    for v in xs:
        try: ys.append(g(v))
        except (ZeroDivisionError, ValueError): ys.append(None)
    mins, maxs = [], []
    for i in range(1, len(xs) - 1):
        a, b, c = ys[i - 1], ys[i], ys[i + 1]
        if None in (a, b, c) or abs(b) > 1e6: continue
        if b < a and b < c: mins.append((round(xs[i], 2), round(b, 6)))
        if b > a and b > c: maxs.append((round(xs[i], 2), round(b, 6)))
    return mins, maxs
# basic facts
out.append(("csc odd, sec even, period 2pi", eq(sp.csc(-x), -sp.csc(x)) and eq(sp.sec(-x), sp.sec(x)) and sp.periodicity(sp.sec(x), x) == 2*pi and sp.periodicity(sp.csc(x), x) == 2*pi))
out.append(("csc min (pi/2,1) max (3pi/2,-1); sec min (0,1) max (pi,-1)", sp.csc(pi/2) == 1 and sp.csc(3*pi/2) == -1 and sp.sec(0) == 1 and sp.sec(pi) == -1))
# gold box: sec x + 1 asymptotes where cos x = 0, companion touches x-axis at pi
out.append(("gold", (sp.cos(pi) + 1) == 0 and sp.sec(pi) + 1 == 0 and sp.sec(pi/2) is sp.zoo))
# Example A
fA = 3*sp.csc(x/2)
mins, maxs = local_ext(fA, 0.001, 4*math.pi - 0.001)
out.append(("A period 4pi; asymptotes 2n pi", sp.periodicity(fA, x) == 4*pi and all(fA.subs(x, 2*n*pi) is sp.zoo for n in range(-1, 3))))
crit = sp.solveset(sp.diff(fA, x), x, sp.Interval.open(0, 4*pi))
out.append(("A local min (pi,3), max (3pi,-3)", crit == sp.FiniteSet(pi, 3*pi) and fA.subs(x, pi) == 3 and fA.subs(x, 3*pi) == -3 and sp.diff(fA, x, 2).subs(x, pi) > 0 and sp.diff(fA, x, 2).subs(x, 3*pi) < 0))
out.append(("A check 3csc(pi/6)=6", fA.subs(x, pi/3) == 6))
# Example B
fB = -2*sp.sec(pi*x)
out.append(("B period 2, asymptotes 1/2+n", sp.periodicity(fB, x) == 2 and all(fB.subs(x, R(1, 2) + n) is sp.zoo for n in range(-2, 3))))
out.append(("B local max (0,-2), min (1,2)", fB.subs(x, 0) == -2 and fB.subs(x, 1) == 2 and sp.diff(fB, x).subs(x, 0) == 0 and sp.diff(fB, x, 2).subs(x, 0) < 0 and sp.diff(fB, x, 2).subs(x, 1) > 0))
out.append(("B check x=1/3 -> -4", fB.subs(x, R(1, 3)) == -4))
# Example C
fC = sp.sec(x - pi/4) + 1
out.append(("C asymptotes 3pi/4 + n pi", all(fC.subs(x, 3*pi/4 + n*pi) is sp.zoo for n in range(-2, 3)) and fC.subs(x, 5*pi/4) == 0))
out.append(("C local min (pi/4,2) max (5pi/4,0)", fC.subs(x, pi/4) == 2 and sp.diff(fC, x, 2).subs(x, pi/4) > 0 and sp.diff(fC, x, 2).subs(x, 5*pi/4) < 0))
# Example D
s = sp.solveset(sp.Eq(sp.sec(x), 2), x, sp.Interval.Ropen(0, 2*pi))
out.append(("D values and solutions", sp.sec(2*pi/3) == -2 and sp.csc(-pi/6) == -2 and s == sp.FiniteSet(pi/3, 5*pi/3)))
# Practice
fa = 4*sp.csc(3*x)
out.append(("(a)", sp.periodicity(fa, x) == 2*pi/3 and all(fa.subs(x, n*pi/3) is sp.zoo for n in range(-2, 4)) and fa.subs(x, pi/6) == 4 and fa.subs(x, pi/2) == -4))
fb = 2*sp.sec(x/2)
out.append(("(b)", sp.periodicity(fb, x) == 4*pi and all(fb.subs(x, pi + 2*n*pi) is sp.zoo for n in range(-1, 4)) and [fb.subs(x, v) for v in (0, 2*pi, 4*pi, 6*pi)] == [2, -2, 2, -2]))
fc = sp.csc(x + pi/3) - 2
out.append(("(c)", all(fc.subs(x, -pi/3 + n*pi) is sp.zoo for n in range(-1, 3)) and sp.simplify(fc.subs(x, pi/6)) == -1 and sp.simplify(fc.subs(x, 7*pi/6)) == -3))
fd = 3*sp.sec(2*x)
out.append(("(d)", fd.subs(x, pi/4) is sp.zoo and fd.subs(x, 3*pi/4) is sp.zoo and [fd.subs(x, v) for v in (0, pi/2, pi)] == [3, -3, 3]))
se = sp.solveset(sp.Eq(sp.csc(x), 2), x, sp.Interval.Ropen(0, 2*pi))
out.append(("(e)", eq(sp.csc(5*pi/4), -sqrt(2)) and sp.sec(-pi) == -1 and eq(sp.sec(7*pi/6), -2*sqrt(3)/3) and se == sp.FiniteSet(pi/6, 5*pi/6)))
par = lambda e: 'even' if eq(e.subs(x, -x), e) else ('odd' if eq(e.subs(x, -x), -e) else 'neither')
out.append(("(f)", [par(e) for e in (sp.sec(x), sp.csc(x), x*sp.csc(x))] == ['even', 'odd', 'even']))
a, k = sp.symbols('a k')
sol = sp.solve([sp.Eq(a*sp.csc(pi/2) + k, 3), sp.Eq(a*sp.csc(3*pi/2) + k, -1)], [a, k])
out.append(("(g) a=2 k=1", sol == {a: 2, k: 1}))
out.append(("(h)", eq(50*sp.sec(pi/4), 50*sqrt(2)) and round(float(50*sqrt(2)), 1) == 70.7 and 50*sp.sec(pi/3) == 100 and sp.sec(pi/2) is sp.zoo))
for n, ok in out:
    print(ok, n)
