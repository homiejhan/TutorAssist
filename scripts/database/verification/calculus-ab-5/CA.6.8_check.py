from sympy import *
x = symbols('x', positive=True)   # positive: ln|x| = ln x, powers real
xr = symbols('xr', real=True)
t = symbols('t', real=True)
def is_anti(F, f, var=x):   # independent check: F' == f
    return simplify(diff(F, var) - f) == 0
# Example A
print(is_anti(2*x**3 + 2/x**2 + Rational(10, 3)*x**Rational(3, 2), 6*x**2 - 4/x**3 + 5*sqrt(x)))
# Example B
print(is_anti(3*sin(x) - 2*exp(x) + 4*log(x) + 5*atan(x), 3*cos(x) - 2*exp(x) + 4/x + 5/(1 + x**2)))
print(simplify(diff(log(-xr), xr) - 1/xr) == 0)   # for x < 0, ln|x| = ln(-x) and its derivative is 1/x
# Example C
print(is_anti(x**3/3 + 2*x - 1/x, (x**2 + 1)**2/x**2), is_anti(sec(x), sin(x)/cos(x)**2))
# Example D
u = symbols('u', real=True)
fD = exp(u) + 2*asin(u) + 3
print(is_anti(fD, exp(u) + 2/sqrt(1 - u**2), u), fD.subs(u, 0) == 4)
# common-mistake claim: int x*sqrt(x) = 2/5 x^(5/2)
print(is_anti(Rational(2, 5)*x**Rational(5, 2), x*sqrt(x)))
# (a)-(f)
print(is_anti(x**4 - 3*x**2 + 7*x, 4*x**3 - 6*x + 7))
print(is_anti(6*sqrt(x) + Rational(2, 3)/x**3, 3/sqrt(x) - 2/x**4))
print(is_anti(-5*cos(x) + tan(x), 5*sin(x) + sec(x)**2))
print(is_anti(x**2 - 5*log(x), (2*x**3 - 5*x)/x**2))
print(is_anti(8*atan(u) - 3*asin(u), 8/(1 + u**2) - 3/sqrt(1 - u**2), u))
print(is_anti(3**x/log(3) - csc(x), 3**x + csc(x)*cot(x)))
# (g)
fg = 2*x**2 - 3*sin(x) + 2
print(is_anti(fg, 4*x - 3*cos(x)), fg.subs(x, 0) == 2)
# (h) solve the initial value problem independently with dsolve
s = Function('s')
sol = dsolve(Eq(s(t).diff(t, 2), 6*t + 4), s(t), ics={s(t).diff(t).subs(t, 0): -1, s(1): 3})
print(simplify(sol.rhs - (t**3 + 2*t**2 - t + 1)) == 0)
