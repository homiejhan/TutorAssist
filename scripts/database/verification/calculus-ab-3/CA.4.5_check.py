from sympy import *
x, t, r = symbols('x t r', real=True)
out = []
def lin(f, a):
    return f.subs(x, a) + diff(f, x).subs(x, a)*(x - a)
def over(f, a, xv):
    """True if L(xv) > f(xv) (overestimate), computed numerically"""
    return float(lin(f, a).subs(x, xv)) > float(f.subs(x, xv))
# A
f = sqrt(x)
L = lin(f, 64)
out.append(("A", L.subs(x, 65) == Rational(129, 16) and abs(float(sqrt(65)) - 8.0622577) < 1e-7 and abs(8.0625 - float(sqrt(65)) - 0.00024) < 5e-6
            and over(f, 64, 65) and diff(f, x, 2).subs(x, 64) < 0))
# B
f = log(x)
L = lin(f, 1)
out.append(("B", expand(L) == x - 1 and L.subs(x, Rational(6, 5)) == Rational(1, 5) and over(f, 1, 1.2) and abs(float(log(1.2)) - 0.1823) < 5e-5
            and simplify(diff(f, x, 2) + 1/x**2) == 0))
# C: build any f with f(3)=5, f'(3)=-2, f''=x^2+1, then check estimate and under
C1 = symbols('C1')
fpp = x**2 + 1
fp = integrate(fpp, (x, 3, x)) - 2
fC = integrate(fp, (x, 3, x)) + 5
out.append(("C", fC.subs(x, 3) == 5 and diff(fC, x).subs(x, 3) == -2 and simplify(diff(fC, x, 2) - fpp) == 0
            and lin(fC, 3).subs(x, Rational(29, 10)) == Rational(26, 5) and not over(fC, 3, 2.9)))
# D
out.append(("D", 160 - 4*(12 - 10) == 152))
# D concave-up sanity: a cooling model with T(10)=160, T'(10)=-4, T''>0, e.g. T = 70 + 90 e^{-k(t-10)} with 90k = 4
k = Rational(4, 90)
T = 70 + 90*exp(-k*(t - 10))
out.append(("D model", T.subs(t, 10) == 160 and diff(T, t).subs(t, 10) == -4 and float(T.subs(t, 12)) > 152))
# practice
f = x**3 - 2*x + 1
out.append(("a", expand(lin(f, 2)) == 10*x - 15))
f = sqrt(x)
out.append(("b", lin(f, 100).subs(x, 99) == Rational(995, 100) and over(f, 100, 99) and abs(float(sqrt(99)) - 9.94987) < 5e-6))
f = cbrt(x)
v = lin(f, 27).subs(x, 26)
out.append(("c", v == 3 - Rational(1, 27) and abs(float(v) - 2.963) < 5e-4 and over(f, 27, 26) and abs(float(cbrt(26)) - 2.9625) < 5e-5))
f = exp(x)
out.append(("d", lin(f, 0).subs(x, Rational(-1, 5)) == Rational(4, 5) and not over(f, 0, -0.2) and abs(float(exp(-0.2)) - 0.8187) < 5e-5))
f = sin(x)
v = lin(f, pi/6).subs(x, Rational(1, 2))
out.append(("e", abs(float(v) - 0.47956) < 5e-6 and over(f, pi/6, 0.5) and abs(float(sin(0.5)) - 0.4794) < 5e-5 and abs(float(Rational(1,2) - pi/6) + 0.02360) < 5e-6))
out.append(("f", 7 + Rational(3, 2)*Rational(2, 5) == Rational(38, 5)))
A = pi*r**2
LA = A.subs(r, 10) + diff(A, r).subs(r, 10)*(r - 10)
out.append(("g", LA.subs(r, Rational(51, 5)) == 104*pi and A.subs(r, Rational(51, 5)) == Rational(10404, 100)*pi and abs(float(104*pi) - 326.7) < 0.05
            and abs(float(Rational(10404, 100)*pi) - 326.9) < 0.05 and abs(float(Rational(4, 100)*pi) - 0.13) < 0.005))
f = x**4 - 4*x
out.append(("h", diff(f, x).subs(x, 1) == 0 and lin(f, 1) == -3 and f.subs(x, Rational(11, 10)) == Rational(-29359, 10000) and not over(f, 1, 1.1)))
for n, ok in out: print(n, ok)
