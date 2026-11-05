from sympy import *
x = symbols('x', real=True)
out = []
def form(num, den, a):
    n = limit(num, x, a); d = limit(den, x, a)
    if n == 0 and d == 0: return '0/0'
    if n.is_infinite and d.is_infinite: return 'inf/inf'
    return 'determinate'
def lhop(num, den, a):
    return limit(diff(num, x)/diff(den, x), x, a)
# A
n, d = exp(3*x) - 1, sin(2*x)
out.append(("A", form(n, d, 0) == '0/0' and lhop(n, d, 0) == Rational(3, 2) and limit(n/d, x, 0) == Rational(3, 2)))
q = (exp(0.003) - 1)/sin(0.002)
out.append(("A numeric", abs(q - 1.502) < 5e-4 and abs(exp(0.003) - 1 - 0.0030045) < 5e-8))
# B
n, d = 1 - cos(3*x), x**2
out.append(("B", form(n, d, 0) == '0/0' and form(diff(n, x), diff(d, x), 0) == '0/0' and limit(diff(n, x, 2)/diff(d, x, 2), x, 0) == Rational(9, 2)
            and limit(n/d, x, 0) == Rational(9, 2) and simplify(1 - cos(3*x) - 2*sin(3*x/2)**2) == 0))
# C
n, d = x**3, exp(2*x)
out.append(("C", form(n, d, oo) == 'inf/inf' and limit(diff(n, x, 3)/diff(d, x, 3), x, oo) == 0 and limit(n/d, x, oo) == 0
            and simplify(diff(n, x)/diff(d, x) - 3*x**2/(2*exp(2*x))) == 0 and abs(float(1000/exp(20)) - 2.1e-6) < 5e-8))
# D
n, d = x**2 + 1, x - 3
out.append(("D", form(n, d, 2) == 'determinate' and limit(n/d, x, 2) == -5 and lhop(n, d, 2) == 4))
# mistake bullet: (x + sin x)/x
out.append(("mistake", limit((x + sin(x))/x, x, oo) == 1))
# practice
n, d = x**3 - 8, x**2 - 4
out.append(("a", form(n, d, 2) == '0/0' and lhop(n, d, 2) == 3 and limit(n/d, x, 2) == 3))
n, d = tan(4*x), 3*x
out.append(("b", form(n, d, 0) == '0/0' and lhop(n, d, 0) == Rational(4, 3) and limit(n/d, x, 0) == Rational(4, 3)))
n, d = exp(x) - 1 - x, x**2
out.append(("c", form(n, d, 0) == '0/0' and form(diff(n, x), diff(d, x), 0) == '0/0' and limit(n/d, x, 0) == Rational(1, 2)))
xp = symbols('xp', positive=True)
out.append(("d", limit(log(xp)**2, xp, oo) == oo and limit(log(xp)**2/xp, xp, oo) == 0 and limit(2*log(xp)/xp, xp, oo) == 0))
n, d = exp(x), x**2
out.append(("e", form(n, d, oo) == 'inf/inf' and limit(n/d, x, oo) == oo))
n, d = x + cos(x), x + 2
out.append(("f", form(n, d, 0) == 'determinate' and limit(n/d, x, 0) == Rational(1, 2) and lhop(n, d, 0) == 1))
# g: linear stand-ins with the given values (Theorem 4 uses only f(4), g(4), f'(4), g'(4))
fs, gs = 6*(x - 4), -3*(x - 4)
out.append(("g", limit(fs/gs, x, 4) == -2 and limit((6*(x - 4) + (x - 4)**2)/(-3*(x - 4) + 5*(x - 4)**3), x, 4) == -2))
n, d = x**5, exp(x/10)
out.append(("h", limit(n/d, x, oo) == 0 and limit(diff(n, x, 5)/diff(d, x, 5), x, oo) == 0 and factorial(5)/Rational(1, 10)**5 == 12000000))
for nm, ok in out: print(nm, ok)
