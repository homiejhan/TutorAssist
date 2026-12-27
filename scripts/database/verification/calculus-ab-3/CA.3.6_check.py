from sympy import *
x = symbols('x', positive=True)
xr = symbols('xr', real=True)
yy = symbols('yy')
def same(a, b, var=x, pts=None):
    if simplify(a - b) == 0: return True
    pts = pts or [0.3, 1.7]
    return all(abs(complex(N((a - b).subs(var, p)))) < 1e-12 for p in pts)
out = []
yA = (4*x**3 - sqrt(x))/(2*x)
out.append(("A rewrite", same(yA, 2*x**2 - x**Rational(-1, 2)/2)))
out.append(("A deriv", same(diff(yA, x), 4*x + x**Rational(-3, 2)/4)))
out.append(("A quotient numerator", same(((12*x**2 - x**Rational(-1, 2)/2)*(2*x) - (4*x**3 - sqrt(x))*2), 16*x**3 + sqrt(x))))
yB = (xr*exp(2*xr) + 1)**3
dB = diff(yB, xr)
out.append(("B", same(dB, 3*(xr*exp(2*xr) + 1)**2*(1 + 2*xr)*exp(2*xr), xr, [-1, 0.4]) and dB.subs(xr, 0) == 3))
fB = lambdify(xr, yB)
out.append(("B numeric", abs((fB(0.001) - fB(-0.001))/0.002 - 3) < 1e-4))
fC = exp(3*xr)/(1 + xr**2)
out.append(("C", same(diff(fC, xr), exp(3*xr)*(3*xr**2 - 2*xr + 3)/(1 + xr**2)**2, xr, [-1, 0.5]) and diff(fC, xr).subs(xr, 0) == 3))
out.append(("C product form", (3*exp(3*xr)/(1 + xr**2) - 2*xr*exp(3*xr)/(1 + xr**2)**2).subs(xr, 0) == 3))
dD = idiff(yy + atan(yy) - xr**2, yy, xr)
out.append(("D", same(dD, 2*xr*(1 + yy**2)/(2 + yy**2), yy, [0.3, -2]) if simplify(dD - 2*xr*(1 + yy**2)/(2 + yy**2)) != 0 else True))
# reverse-role check: dx/dy from x^2 = y + atan y
dxdy = diff(yy + atan(yy), yy)/(2*xr)
out.append(("D reverse", simplify(1/dxdy - 2*xr*(1 + yy**2)/(2 + yy**2)) == 0))
# practice
out.append(("a", same(diff(6/(5*x**3), x), -Rational(18, 5)/x**4)))
out.append(("b", same(diff(xr**2*cos(4*xr), xr), 2*xr*cos(4*xr) - 4*xr**2*sin(4*xr), xr)))
out.append(("c", same(diff(log(sqrt(x)/(x + 1)), x), 1/(2*x) - 1/(x + 1))))
out.append(("d", same(diff((3*xr - 1)**4/(xr**2 + 2), xr), (3*xr - 1)**3*(6*xr**2 + 2*xr + 24)/(xr**2 + 2)**2, xr)))
out.append(("e", same(diff(exp(sin(xr**2)), xr), 2*xr*cos(xr**2)*exp(sin(xr**2)), xr)))
out.append(("f", same(diff(asin(exp(xr)), xr), exp(xr)/sqrt(1 - exp(2*xr)), xr, [-0.5, -3])))
out.append(("g", simplify(idiff(xr**2*yy + exp(yy) - 3*xr, yy, xr) - (3 - 2*xr*yy)/(xr**2 + exp(yy))) == 0))
# h'(1) depends only on f(1), f'(1), g(2), g'(2): use linear stand-ins with exactly those values
fs = 2 - (xr - 1); gs = 3 + 4*(xr - 2)
assert fs.subs(xr, 1) == 2 and diff(fs, xr) == -1 and gs.subs(xr, 2) == 3 and diff(gs, xr) == 4
num = diff(fs*gs.subs(xr, 2*xr), xr).subs(xr, 1)
out.append(("h", num == 13))
for n, v in out: print(n, v)
