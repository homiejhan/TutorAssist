from sympy import *
x, t = symbols('x t', real=True)
f = Function('f')

def same_antideriv(F, integrand):
    return simplify(diff(F, x) - integrand) == 0

# Example A
print(same_antideriv(Rational(1,3)*x*exp(3*x) - Rational(1,9)*exp(3*x), x*exp(3*x)))
# Example B
B = integrate(x**2*log(x), (x, 1, E))
print(simplify(B - (2*E**3 + 1)/9) == 0, abs(float(B) - 4.5746) < 1e-3)
# Example C
print(same_antideriv(Rational(1,2)*x**2*sin(2*x) + Rational(1,2)*x*cos(2*x) - Rational(1,4)*sin(2*x), x**2*cos(2*x)))
# Example D
print(same_antideriv(exp(2*x)*(2*sin(x) - cos(x))/5, exp(2*x)*sin(x)))
# Practice
print(same_antideriv(Rational(1,4)*x*sin(4*x) + Rational(1,16)*cos(4*x), x*cos(4*x)))          # a
print(same_antideriv((2*x - 1)*exp(x), (2*x + 1)*exp(x)))                                         # b
Fc = Rational(2,3)*x**Rational(3,2)*log(x) - Rational(4,9)*x**Rational(3,2)
print(same_antideriv(Fc, sqrt(x)*log(x)))
c = Fc.subs(x, E) - Fc.subs(x, 1)
from mpmath import quad as mq, sqrt as ms, log as ml, e as me
print(abs(mq(lambda u: ms(u)*ml(u), [1, me]) - float(c)) < 1e-9)
print(simplify(c - (Rational(2,9)*E**Rational(3,2) + Rational(4,9))) == 0, abs(float(c) - 1.440) < 1e-3)  # c
print(same_antideriv(exp(2*x)*(x**3/2 - Rational(3,4)*x**2 + Rational(3,4)*x - Rational(3,8)), x**3*exp(2*x)))  # d
print(same_antideriv(exp(3*x)*(sin(x) + 3*cos(x))/10, exp(3*x)*cos(x)))                         # e
print(same_antideriv(x*atan(3*x) - log(1 + 9*x**2)/6, atan(3*x)))                                # f
g = integrate(t*exp(-t/2), (t, 0, 4))
print(simplify(g - (4 - 12*exp(-2))) == 0, abs(float(g) - 2.376) < 1e-3)                          # g
# h: test with a concrete f meeting the conditions, and the general parts identity
# general: int_0^2 x f'' = 2 f'(2) - 0*f'(0) - (f(2) - f(0))
h_general = 2*5 - 0*1 - (7 - 3)
# concrete polynomial with f(0)=3, f(2)=7, f'(0)=1, f'(2)=5
a0,a1,a2,a3 = symbols('a0:4')
P = a0 + a1*x + a2*x**2 + a3*x**3
sol = solve([P.subs(x,0)-3, P.subs(x,2)-7, diff(P,x).subs(x,0)-1, diff(P,x).subs(x,2)-5], [a0,a1,a2,a3])
Pc = P.subs(sol)
print(h_general == 6, integrate(x*diff(Pc, x, 2), (x, 0, 2)) == 6)
