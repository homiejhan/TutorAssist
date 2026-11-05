from sympy import *
x, t = symbols('x t', real=True)
out = []

def chart(e, cuts, lo=None, hi=None):
    pts = [lo if lo is not None else cuts[0] - 5] + list(cuts) + [hi if hi is not None else cuts[-1] + 5]
    return ''.join('+' if float(e.subs(x, (a + b) / 2)) > 0 else '-' for a, b in zip(pts[:-1], pts[1:]))

# Example A
f = x**3 - 3*x**2 - 9*x + 27
out.append(("A factor", expand((x - 3)**2*(x + 3) - f) == 0))
out.append(("A f' f''", chart(diff(f, x), [-1, 1, 3]) == '+--+' and chart(diff(f, x, 2), [-1, 1, 3]) == '--++'))
out.append(("A key pts", [f.subs(x, v) for v in (-3, -1, 0, 1, 3)] == [0, 32, 27, 16, 0]))
# Example B
g = 4*x/(x**2 - 4)
out.append(("B odd", simplify(g.subs(x, -x) + g) == 0))
out.append(("B HA", limit(g, x, oo) == 0 and limit(g, x, -oo) == 0))
out.append(("B VA", limit(g, x, 2, '+') == oo and limit(g, x, 2, '-') == -oo and limit(g, x, -2, '+') == oo and limit(g, x, -2, '-') == -oo))
out.append(("B g'", simplify(diff(g, x) + 4*(x**2 + 4)/(x**2 - 4)**2) == 0))
out.append(("B g''", simplify(diff(g, x, 2) - 8*x*(x**2 + 12)/(x**2 - 4)**3) == 0 and chart(diff(g, x, 2), [-2, 0, 2]) == '-+-+'))
out.append(("B values", g.subs(x, 3) == Rational(12, 5) and g.subs(x, 1) == Rational(-4, 3)))
# Example C: possible sketch y = (x^3-12x)/8 + 1 satisfies the conditions
fc = (x**3 - 12*x)/8 + 1
out.append(("C points", [fc.subs(x, v) for v in (-2, 0, 2)] == [3, 1, -1]))
out.append(("C f'", chart(diff(fc, x), [-2, 2]) == '+-+' and chart(diff(fc, x, 2), [0]) == '-+'))
# Example D
fd = -x**3/3 + x**2 + 3*x
fdp = diff(fd, x)
out.append(("D f'", expand(fdp - (-x**2 + 2*x + 3)) == 0 and solveset(fdp, x, Reals) == FiniteSet(-1, 3)))
out.append(("D vertex", solveset(diff(fdp, x), x, Reals) == FiniteSet(1) and fdp.subs(x, 1) == 4))
out.append(("D shape", chart(fdp, [-1, 3]) == '-+-' and solveset(diff(fd, x, 2), x, Reals) == FiniteSet(1)))
out.append(("D windows", fd.subs(x, -3) == 9 and fdp.subs(x, -3) == -12 and fdp.subs(x, 5) == -12))
# Practice a
fa = x**4 - 10*x**2 + 16
out.append(("a", solveset(fa, x, Reals) == FiniteSet(-sqrt(2), sqrt(2), -2*sqrt(2), 2*sqrt(2)) and chart(diff(fa, x), [-2.236, 0, 2.236]) == '-+-+'
            and fa.subs(x, sqrt(5)) == -9 and fa.subs(x, 0) == 16 and simplify(fa.subs(x, sqrt(Rational(5, 3))) - Rational(19, 9)) == 0
            and chart(diff(fa, x, 2), [-1.291, 1.291]) == '+-+'))
fcc = 8/(x**2 + 4)
out.append(("c", fcc.subs(x, 0) == 2 and limit(fcc, x, oo) == 0 and simplify(diff(fcc, x) + 16*x/(x**2 + 4)**2) == 0
            and simplify(diff(fcc, x, 2) - 16*(3*x**2 - 4)/(x**2 + 4)**3) == 0 and fcc.subs(x, 2/sqrt(3)) == Rational(3, 2)))
# d: candidate graph 2*cbrt((x-1)^2) - 2
cr = lambda v: -abs(v)**(1/3) if v < 0 else v**(1/3)
F = lambda v: 2*cr((v - 1)**2) - 2
d1 = lambda v, h=1e-5: (F(v + h) - F(v - h)) / (2*h)
d2 = lambda v, h=1e-3: (F(v + h) - 2*F(v) + F(v - h)) / h**2
out.append(("d", F(1) == -2 and d1(0) < 0 and d1(2) > 0 and d2(0) < 0 and d2(2) < 0 and d2(-2) < 0 and d2(4) < 0))
# e
fep = x*(x - 2)**2
fe = integrate(fep, x)
out.append(("e antiderivative", simplify(fe - (x**4/4 - 4*x**3/3 + 2*x**2)) == 0 and fe.subs(x, 0) == 0))
out.append(("e signs", chart(fep, [0, 2]) == '-++' and expand(diff(fep, x) - (x - 2)*(3*x - 2)) == 0 and chart(diff(fep, x), [Rational(2, 3), 2]) == '+-+'))
# f
ff = (x**3 - 3*x**2 - 9*x)/9
ffp = diff(ff, x)
out.append(("f", simplify(ffp - (x + 1)*(x - 3)/3) == 0 and solveset(diff(ff, x, 2), x, Reals) == FiniteSet(1) and ffp.subs(x, 1) == Rational(-4, 3)
            and chart(ffp, [-1, 3]) == '+-+'))
# g
P = 1000/(1 + 9*exp(-Rational(44, 100)*t))
out.append(("g", P.subs(t, 0) == 100 and limit(P, t, oo) == 1000 and abs(float(log(9)/0.44) - 5) < 0.01
            and diff(P, t).subs(t, 1) > 0 and diff(P, t, 2).subs(t, 2) > 0 and diff(P, t, 2).subs(t, 8) < 0))
for n, v in out:
    print(v, n)
