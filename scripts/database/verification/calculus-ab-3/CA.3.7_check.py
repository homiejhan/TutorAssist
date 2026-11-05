from sympy import *
x, t = symbols('x t', real=True)
yy = symbols('yy')
def same(a, b): return simplify(a - b) == 0
def implicit2(F):
    """second derivative of y defined by F(x, y) = 0, independently via sympy idiff"""
    return idiff(F, yy, x, 2)
out = []
y = 2*x**4 - 3*x**3 + x - 7
ds = [diff(y, x, k) for k in range(1, 6)]
out.append(("A", same(ds[0], 8*x**3 - 9*x**2 + 1) and same(ds[1], 24*x**2 - 18*x) and same(ds[2], 48*x - 18) and ds[3] == 48 and ds[4] == 0))
f = x*exp(-x**2)
out.append(("B f'", same(diff(f, x), exp(-x**2)*(1 - 2*x**2))))
out.append(("B f''", same(diff(f, x, 2), exp(-x**2)*(4*x**3 - 6*x)) and same(diff(f, x, 2).subs(x, 1), -2/E)))
fl = lambdify(x, f)
sd = (fl(1.001) - 2*fl(1) + fl(0.999))/1e-6
out.append(("B numeric", abs(sd - (-0.7358)) < 5e-4 and abs(float(-2/E) + 0.7358) < 5e-5))
d2 = implicit2(x**2 + 4*yy**2 - 16)
# simplify on the curve: replace x^2 by 16 - 4y^2
out.append(("C formula", same(d2.subs(x**2, 16 - 4*yy**2), -1/yy**3) or same(simplify(d2).subs(x, sqrt(16 - 4*yy**2)), -1/yy**3)))
out.append(("C value", same(d2.subs({x: 0, yy: 2}), Rational(-1, 8)) and diff(sqrt(16 - x**2)/2, x, 2).subs(x, 0) == Rational(-1, 8)))
out.append(("D", same(diff(cos(3*x), x, 20), 3**20*cos(3*x)) and [simplify(diff(cos(3*x), x, k)) for k in range(1, 5)] == [-3*sin(3*x), -9*cos(3*x), 27*sin(3*x), 81*cos(3*x)]))
# practice
y = x**5 - 4*x**3 + 6*x
out.append(("a", same(diff(y, x, 2), 20*x**3 - 24*x) and diff(y, x, 5) == 120 and diff(y, x, 6) == 0))
out.append(("b", same(diff(sqrt(2*x + 1), x, 2), -(2*x + 1)**Rational(-3, 2))))
xp = symbols('xp', positive=True)
out.append(("c", same(diff(xp*log(xp), xp, 3), -1/xp**2)))
out.append(("d", same(diff(tan(x), x, 2), 2*sec(x)**2*tan(x))))
out.append(("e", all(same(diff(exp(-2*x), x, n), (-2)**n*exp(-2*x)) for n in range(1, 9))))
d2 = implicit2(x**3 + yy**3 - 8)
cand = -16*x/yy**5
# on the curve y^3 = 8 - x^3: compare at sample points of the curve
pts = [(v, (8 - v**3)**(1/3)) for v in [0.5, 1.0, 1.5]]
out.append(("f", all(abs(float(d2.subs({x: a, yy: b})) - float(cand.subs({x: a, yy: b}))) < 1e-9 for a, b in pts)
            and same(d2, -2*x*(yy**3 + x**3)/yy**5)))
d2 = implicit2(x*yy + yy**2 - 6)
out.append(("g", (1*2 + 4 == 6) and same(d2.subs({x: 1, yy: 2}), Rational(12, 125))))
s = 2*t**3 - 15*t**2 + 24*t
out.append(("h", diff(s, t, 2).subs(t, 2) == -6 and diff(s, t, 3) == 12))
for n, v in out: print(n, v)
