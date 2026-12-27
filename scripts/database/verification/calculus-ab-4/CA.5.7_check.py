from sympy import *
x = symbols('x', real=True)
out = []

def classify(f, a=-oo, b=oo):
    fp, f2 = diff(f, x), diff(f, x, 2)
    res = {}
    for c in solveset(fp, x, Interval.open(a, b)):
        s = simplify(f2.subs(x, c))
        res[c] = ('max' if s < 0 else 'min' if s > 0 else 'inc', simplify(f.subs(x, c)))
    return res

# Example A
r = classify(2*x**3 + 3*x**2 - 36*x + 1)
out.append(("A", r == {-3: ('max', 82), 2: ('min', -43)}))
fp = diff(2*x**3 + 3*x**2 - 36*x + 1, x)
out.append(("A FDT", [fp.subs(x, v) for v in (-4, 0, 3)] == [36, -36, 36]))
out.append(("A f''", diff(2*x**3 + 3*x**2 - 36*x + 1, x, 2).subs(x, -3) == -30))
# Example B
g = 2*sin(x) - x
r = classify(g, 0, 2*pi)
out.append(("B", r[pi/3][0] == 'max' and r[5*pi/3][0] == 'min'))
out.append(("B values", abs(float(g.subs(x, pi/3)) - 0.685) < 1e-3 and abs(float(g.subs(x, 5*pi/3)) + 6.968) < 1e-3))
out.append(("B g'' values", simplify(diff(g, x, 2).subs(x, pi/3) + sqrt(3)) == 0 and simplify(diff(g, x, 2).subs(x, 5*pi/3) - sqrt(3)) == 0))
out.append(("B neighbors", abs(float(g.subs(x, 1)) - 0.683) < 1e-3 and abs(float(g.subs(x, 1.1)) - 0.682) < 1e-3))
# Example C
f = 3*x**5 - 5*x**3
r = classify(f)
out.append(("C", r == {-1: ('max', 2), 0: ('inc', 0), 1: ('min', -2)}))
out.append(("C FDT at 0", diff(f, x).subs(x, Rational(-1, 2)) < 0 and diff(f, x).subs(x, Rational(1, 2)) < 0))
out.append(("C values", f.subs(x, Rational(-1, 2)) == Rational(-3, 32) + Rational(5, 8) and f.subs(x, Rational(1, 2)) == Rational(3, 32) - Rational(5, 8)))
# Example D: conceptual, from Theorem 5 (Demana p. 215)
D = {-2: (0, 5), 0: (0, 0), 4: (3, -2)}
cl = {k: ('min' if fp_ == 0 and f2_ > 0 else 'max' if fp_ == 0 and f2_ < 0 else 'cannot' if fp_ == 0 else 'neither') for k, (fp_, f2_) in D.items()}
out.append(("D", cl == {-2: 'min', 0: 'cannot', 4: 'neither'}))
# Practice
out.append(("a", classify(x**3 - 3*x**2 - 24*x + 2) == {-2: ('max', 30), 4: ('min', -78)}))
out.append(("b", classify(2*x + 18/x) == {-3: ('max', -12), 3: ('min', 12)}))
out.append(("c", classify(x*exp(x)) == {-1: ('min', -exp(-1))}))
r = classify(cos(2*x) + 2*cos(x), 0, 2*pi)
out.append(("d", r == {pi: ('max', -1), 2*pi/3: ('min', Rational(-3, 2)), 4*pi/3: ('min', Rational(-3, 2))}))
out.append(("d f''", simplify(diff(cos(2*x) + 2*cos(x), x, 2).subs(x, 2*pi/3)) == 3))
fe = x**6 - 6*x**5
r = classify(fe)
out.append(("e", r == {0: ('inc', 0), 5: ('min', -3125)} and diff(fe, x).subs(x, -Rational(1, 2)) < 0 and diff(fe, x).subs(x, Rational(1, 2)) < 0))
ff = (x - 2)**4 + 1
r = classify(ff)
out.append(("f", r == {2: ('inc', 1)} and diff(ff, x).subs(x, 1) < 0 and diff(ff, x).subs(x, 3) > 0))
G = {-1: (0, -4), 2: (0, 0), 5: (0, 6), 7: (4, 0)}
cl = {k: ('min' if a == 0 and b > 0 else 'max' if a == 0 and b < 0 else 'cannot' if a == 0 else 'neither') for k, (a, b) in G.items()}
out.append(("g", cl == {-1: 'max', 2: 'cannot', 5: 'min', 7: 'neither'}))
A = Rational(2, 100)*x + 50 + 800/x
crit = solveset(diff(A, x), x, Interval.open(0, oo))
out.append(("h", crit == FiniteSet(200) and diff(A, x, 2).subs(x, 200) > 0 and A.subs(x, 200) == 58))
for n, v in out:
    print(v, n)
