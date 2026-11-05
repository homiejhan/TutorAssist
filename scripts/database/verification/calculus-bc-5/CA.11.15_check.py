from sympy import *
x = symbols('x', positive=True)
def isanti(F, f, pts=(1.3, 2.1, 3.7)):
    d = diff(F, x) - f
    return all(abs(N(d.subs(x, p))) < 1e-12 for p in pts)
# A
f = (4*x**2 - 4)/(x**3 + 2*x**2)
print('A', simplify(apart(f, x) - (1/x - 2/x**2 + 3/(x + 2))) == 0, isanti(log(x) + 2/x + 3*log(x + 2), f))
# B
f = (x**2 + 4*x + 5)/((x - 1)*(x**2 + 4))
print('B', simplify(apart(f, x) - (2/(x - 1) + (-x + 3)/(x**2 + 4))) == 0,
      isanti(2*log(x - 1) - log(x**2 + 4)/2 + Rational(3, 2)*atan(x/2), f, (1.5, 2.4, 5.0)))
# C
f = (2*x + 5)/(x*(x**2 + 2*x + 5))
print('C', simplify(apart(f, x) - (1/x - x/(x**2 + 2*x + 5))) == 0,
      isanti(log(x) - log(x**2 + 2*x + 5)/2 + atan((x + 1)/2)/2, f))
# D
f = (x**3 + 2*x + 2)/(x**2 + 1)**2
F = log(x**2 + 1)/2 - 1/(2*(x**2 + 1)) + atan(x) + x/(x**2 + 1)
print('D', simplify(apart(f, x) - (x/(x**2 + 1) + (x + 2)/(x**2 + 1)**2)) == 0, isanti(F, f), diff(F, x).subs(x, 0) == 2)
print('D last piece', isanti(atan(x) + x/(x**2 + 1), 2/(x**2 + 1)**2))
# a: forms -- check apart produces the same denominators structure (count constants = degree)
fa = (x**2 + 1)/((x - 3)**2*(x**2 + x + 1)**2)
terms = Add.make_args(apart(fa, x))
print('a(i)', len(terms) == 4, degree((x - 3)**2*(x**2 + x + 1)**2, x) == 6, discriminant(x**2 + x + 1, x) == -3)
fb = (2*x + 1)/(x**3*(x**2 + 9))
print('a(ii)', len(Add.make_args(apart(fb, x))) == 4, degree(x**3*(x**2 + 9), x) == 5)
# b
f = (x + 5)/(x**2*(x - 1))
print('b', simplify(apart(f, x) - (-6/x - 5/x**2 + 6/(x - 1))) == 0, isanti(6*log((x - 1)/x) + 5/x, f, (1.5, 2.2, 4.0)))
# c
f = (2*x + 3)/(x + 1)**2
print('c', isanti(2*log(x + 1) - 1/(x + 1), f))
# d
Id = integrate((x**2 + 2)/(x*(x**2 + 4)), (x, 1, 2))
ans = log(2)/2 + log(Rational(8, 5))/4
print('d', simplify(Id - ans) == 0, round(float(ans), 3) == 0.464)
# e
f = (x**3 + x**2)/(x**2 - 2*x + 1)
q, rr = div(x**3 + x**2, x**2 - 2*x + 1, x)
print('e', q == x + 3, rr == 5*x - 3, isanti(x**2/2 + 3*x + 5*log(x - 1) - 2/(x - 1), f, (1.5, 2.5, 4.0)))
# f
f = (2*x**3 + x**2 + 5*x + 2)/(x**2 + 2)**2
print('f', simplify(apart(f, x) - ((2*x + 1)/(x**2 + 2) + x/(x**2 + 2)**2)) == 0,
      isanti(log(x**2 + 2) + atan(x/sqrt(2))/sqrt(2) - 1/(2*(x**2 + 2)), f))
# g
Ig = integrate(1/(x*(x**2 + 1)), (x, 1, sqrt(3)))
print('g', simplify(Ig - log(Rational(3, 2))/2) == 0, round(float(log(1.5)/2), 3) == 0.203)
