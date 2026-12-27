from sympy import *
x, t, C = symbols('x t C')
xp = symbols('xp', positive=True)
def sol(y, lhs_minus_rhs, var=x):
    return simplify(lhs_minus_rhs(y, var)) == 0
# A
y = 2*exp(x) + C*exp(-2*x)
print('A', simplify(diff(y, x) + 2*y - 6*exp(x)) == 0, simplify(dsolve(Derivative(Function('f')(x), x) + 2*Function('f')(x) - 6*exp(x)).rhs.subs(Symbol('C1'), C) - y) == 0)
# B
y = xp**2*(sin(xp) + 2)
print('B', simplify(xp*diff(y, xp) - 2*y - xp**3*cos(xp)) == 0, simplify(y.subs(xp, pi) - 2*pi**2) == 0,
      simplify(exp(integrate(-2/xp, xp)) - xp**-2) == 0)
# C
I = 3*(1 - exp(-4*t))
print('C', simplify(2*diff(I, t) + 8*I - 24) == 0, I.subs(t, 0) == 0, round(float(I.subs(t, 0.5)), 2) == 2.59, limit(I, t, oo) == 3)
# D
y = Rational(2, 5)*(50 + t) - 1000/(50 + t)
V = 100 + 2*t
print('D', simplify(diff(y, t) - (Rational(4, 5) - 2*y/V)) == 0, y.subs(t, 0) == 0, y.subs(t, 50) == 30, V.subs(t, 50) == 200,
      Rational(30, 200) == Rational(15, 100), limit(y/V, t, oo) == Rational(1, 5))
# a
y = exp(2*x) + C*exp(x)
print('a', simplify(diff(y, x) - y - exp(2*x)) == 0)
# b
y = xp**2 + 1/xp
print('b', simplify(diff(y, xp) + y/xp - 3*xp) == 0, y.subs(xp, 1) == 2)
# c
y = 2 + C*exp(-x**2)
print('c', simplify(diff(y, x) + 2*x*y - 4*x) == 0)
# d
y = (sin(xp) - xp*cos(xp) + C)/xp**3
print('d', simplify(xp*diff(y, xp) + 3*y - sin(xp)/xp) == 0, simplify(diff(sin(x) - x*cos(x), x) - x*sin(x)) == 0)
# e
y = sin(x) + 3*cos(x)
print('e', simplify(cos(x)*diff(y, x) + sin(x)*y - 1) == 0, y.subs(x, 0) == 3, simplify(diff(log(sec(x)), x) - tan(x)) == 0)
# f
I = 5*(exp(-t) - exp(-3*t))
tm = solve(diff(I, t), t)
tm = [s for s in tm if s.is_real][0]
Imax = simplify(I.subs(t, tm))
print('f', simplify(diff(I, t) + 3*I - 10*exp(-t)) == 0, I.subs(t, 0) == 0, simplify(tm - log(3)/2) == 0, round(float(tm), 3) == 0.549,
      simplify(Imax - 10/(3*sqrt(3))) == 0, round(float(Imax), 2) == 1.92, diff(I, t, 2).subs(t, tm) < 0)
# g
y = Rational(1, 10)*(20 + t) - 800/(20 + t)**2
V = 20 + t
print('g', simplify(diff(y, t) - (Rational(3, 10) - 2*y/V)) == 0, y.subs(t, 0) == 0, solve(V - 40, t) == [20], y.subs(t, 20) == Rational(7, 2))
# h: linear check by hand (conceptual): (iii) xy' = y + x^3 -> y' - y/x = x^2
yy = Function('y')(x)
print('h', simplify((x*diff(yy, x) - yy - x**3)/x - (diff(yy, x) - yy/x - x**2)) == 0)
# h: linearity of all four, F(x, Y, Yp) = 0 is linear iff its Hessian in (Y, Yp) vanishes
Y, Yp = symbols('Y Yp', positive=True)
def lin(F): return all(simplify(e) == 0 for e in hessian(F, (Y, Yp)))
print('h all', lin(Yp + x**2*Y - exp(x)), not lin(Yp + sqrt(Y) - x**2), lin(x*Yp - Y - x**3), not lin(Y*Yp - x))
