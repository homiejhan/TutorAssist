from sympy import *
x, t = symbols('x t')
def same(a, b): return simplify(a - b) == 0
out = []
# Example A
y = cos(3*x**2 - 5*x)
out.append(("A", same(diff(y, x), -(6*x - 5)*sin(3*x**2 - 5*x))))
fA = lambdify(x, y)
out.append(("A check", abs((fA(1.001) - fA(0.999))/0.002 - 0.9093) < 5e-4 and abs(sin(2).evalf() - 0.9093) < 5e-5))
# Example B
y = sqrt(x**3 + 8)
d = diff(y, x)
out.append(("B deriv", same(d, 3*x**2/(2*sqrt(x**3 + 8)))))
out.append(("B point/slope", y.subs(x, 2) == 4 and d.subs(x, 2) == Rational(3, 2)))
out.append(("B line", expand(4 + Rational(3, 2)*(x - 2)) == Rational(3, 2)*x + 1))
f = lambdify(x, y)
print("  B secant values", f(2.01), f(1.99), (f(2.01) - f(1.99))/0.02)
out.append(("B secant", round(f(2.01), 5) == 4.01505 and round(f(1.99), 5) == 3.98505 and abs((f(2.01)-f(1.99))/0.02 - 1.5) < 5e-4))
# Example C
y = cos(pi*x)**3
d = diff(y, x)
out.append(("C deriv", same(d, -3*pi*cos(pi*x)**2*sin(pi*x))))
out.append(("C value", same(d.subs(x, Rational(1, 3)), -3*sqrt(3)*pi/8) and abs(float(-3*sqrt(3)*pi/8) + 2.04) < 0.005))
# Example D table
F = {1: 3, 2: 1, 4: -2}; Fp = {1: -2, 2: 6, 4: 7}; G = {1: 4, 2: 1, 4: 2}; Gp = {1: 5, 2: -3, 4: Rational(1, 2)}
out.append(("D h'(2)", Fp[G[2]]*Gp[2] == 6))
out.append(("D m'(2)", Fp[2**2]*2*2 == 28))
# Practice
out.append(("a", same(diff((5*x**2 - 3)**4, x), 40*x*(5*x**2 - 3)**3)))
out.append(("b", same(diff(sin(7 - 2*x**3), x), -6*x**2*cos(7 - 2*x**3))))
out.append(("c", same(diff(3/sqrt(1 - 4*x), x), 6/(1 - 4*x)**Rational(3, 2))))
out.append(("d", same(diff(sec(3*x)**2, x), 6*sec(3*x)**2*tan(3*x))))
out.append(("e", same(diff(x*sqrt(9 - x**2), x), (9 - 2*x**2)/sqrt(9 - x**2))))
F = {1: 2, 2: 5, 3: 1}; Fp = {1: -3, 2: Rational(1, 2), 3: 6}; G = {1: 3, 2: 1, 3: 2}; Gp = {1: 4, 2: -2, 3: 5}
out.append(("f h'(3)", Fp[G[3]]*Gp[3] == Rational(5, 2)))
out.append(("f k'(1)", Gp[F[1]]*Fp[1] == 6))
# (g) piecewise graphs
fpw = Piecewise((-x + 4, x <= 3), (x - 2, True))
gpw = Piecewise((2*x, x <= 2), (-Rational(1, 2)*x + 5, True))
out.append(("g continuity", fpw.subs(x, 3) == (x - 2).subs(x, 3) and gpw.subs(x, 2) == (-Rational(1,2)*x+5).subs(x, 2)))
h = fpw.subs(x, gpw)
hp = (h.subs(x, 1 + Rational(1, 10**6)) - h.subs(x, 1 - Rational(1, 10**6)))/(2*Rational(1, 10**6))
out.append(("g h'(1)", simplify(hp) == -2))
k = gpw.subs(x, fpw)
kp = (k.subs(x, 5 + Rational(1, 10**6)) - k.subs(x, 5 - Rational(1, 10**6)))/(2*Rational(1, 10**6))
out.append(("g k'(5)", simplify(kp) == Rational(-1, 2)))
# (h) snowball
V = Rational(4, 3)*pi*(6 - Rational(1, 2)*t)**3
dV = diff(V, t)
out.append(("h", same(dV, -2*pi*(6 - t/2)**2) and same(dV.subs(t, 4), -32*pi) and abs(float(32*pi) - 100.5) < 0.05))
for n, v in out: print(n, v)
