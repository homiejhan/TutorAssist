from sympy import *
from scipy.integrate import quad
from scipy.stats import norm
import math
x, t, r = symbols('x t r', positive=True)

# Example A
p = 40 - 2*sqrt(x); P = p.subs(x, 100)
CS = integrate(p - P, (x, 0, 100))
print('A', P == 20, CS == Rational(2000, 3), round(float(CS), 2) == 666.67, diff(p, x, 2).subs(x, 50) > 0, CS < 1000)
# Example B trapezoid
c = [0, 3.2, 7.4, 8.1, 6.0, 3.6, 1.6, 0.5, 0]
T = 2/2*(c[0] + 2*sum(c[1:-1]) + c[-1])
F = 5/T
print('B', abs(T - 60.8) < 1e-9, round(F, 4) == 0.0822, round(F*60, 1) == 4.9)
# Example C
k = symbols('k', positive=True)
ks = solve(integrate(k*x**2, (x, 0, 3)) - 1, k)[0]
f = ks*x**2
print('C', ks == Rational(1, 9), integrate(f, (x, 1, 2)) == Rational(7, 27), round(float(Rational(7, 27)), 3) == 0.259,
      integrate(x*f, (x, 0, 3)) == Rational(9, 4))
# Example D normal
pd = norm.cdf(50.8, 50, 0.4) - norm.cdf(49.5, 50, 0.4)
pq = quad(lambda s: 1/(0.4*math.sqrt(2*math.pi))*math.exp(-(s-50)**2/0.32), 49.5, 50.8)[0]
print('D', abs(pd - pq) < 1e-9, round(pd, 3) == 0.872, 0.68 < pd < 0.95, pd)
# Poiseuille derivation
Pp, eta, l, R = symbols('P eta l R', positive=True)
v = Pp/(4*eta*l)*(R**2 - r**2)
print('Poiseuille', simplify(integrate(2*pi*r*v, (r, 0, R)) - pi*Pp*R**4/(8*eta*l)) == 0)
# (a)
p = 900 - Rational(6, 100)*x**2; P = p.subs(x, 100)
print('a', P == 300, integrate(p - P, (x, 0, 100)) == 40000)
# (b)
p = 50*exp(-Rational(2, 100)*x); P = p.subs(x, 50)
CS = integrate(p - P, (x, 0, 50))
print('b', simplify(CS - 2500*(1 - 2*exp(-1))) == 0, round(float(CS), 2) == 660.60, float(CS))
# (c)
Fc = math.pi*5000*0.01**4/(8*0.03*2.5)
print('c', round(Fc*1e4, 2) == 2.62, round((1 - 0.9**4)*100) == 34, abs(0.9**4 - 0.6561) < 1e-12)
# (d)
I = integrate(10*t*exp(-t/2), (t, 0, 12))
print('d', simplify(I - 10*(4 - 28*exp(-6))) == 0, round(float(I), 2) == 39.31, round(5/float(I), 4) == 0.1272, round(5/float(I)*60, 1) == 7.6)
print('d antideriv', simplify(diff(-2*t*exp(-t/2) - 4*exp(-t/2), t) - t*exp(-t/2)) == 0)
# (e)
ks = solve(integrate(k*(4 - x**2), (x, 0, 2)) - 1, k)[0]
f = ks*(4 - x**2)
print('e', ks == Rational(3, 16), integrate(f, (x, 0, 1)) == Rational(11, 16), integrate(x*f, (x, 0, 2)) == Rational(3, 4))
# (f)
f = exp(-t/4)/4
print('f', integrate(f, (t, 0, oo)) == 1, simplify(integrate(f, (t, 0, 2)) - (1 - exp(-Rational(1, 2)))) == 0,
      round(float(1 - exp(-0.5)), 3) == 0.393, simplify(integrate(f, (t, 8, oo)) - exp(-2)) == 0, round(float(exp(-2)), 3) == 0.135)
# (g)
pg = norm.cdf(30, 24, 3) - norm.cdf(20, 24, 3)
pg2 = quad(lambda s: 1/(3*math.sqrt(2*math.pi))*math.exp(-(s-24)**2/18), 20, 30)[0]
print('g', abs(pg - pg2) < 1e-9, round(pg, 3) == 0.886, (24 - 6, 24 + 6) == (18, 30), pg)
# (h)
print('h', integrate(2*x, (x, 0, 1)) == 1, integrate(x - Rational(1, 2), (x, 0, 2)) == 1, (Rational(1, 4) - Rational(1, 2)) < 0,
      integrate(1/x**2, (x, 1, oo)) == 1)
