from sympy import *
import math
x, t = symbols('x t')
def say(label, ok): print(label, bool(ok))
def taylor(f, a, n, var=x):
    return sum(diff(f, var, k).subs(var, a)/factorial(k)*(var-a)**k for k in range(n+1))

# Example A
f = x*exp(x)
P = expand(taylor(f, 0, 4))
say('A P4', simplify(P - (x + x**2 + x**3/2 + x**4/6)) == 0)
say('A table', [simplify(diff(f,x,k) - (x+k)*exp(x)) for k in range(5)] == [0]*5)
say('A P4(0.1)', abs(float(P.subs(x, 0.1)) - 0.110517) < 5e-7 and abs(0.1*math.exp(0.1) - 0.110517) < 5e-7)
say('A pieces', abs(0.1**4/6 - 0.0000167) < 1e-7)
# Example B
f = sqrt(x)
P = taylor(f, 4, 3)
say('B P3', simplify(P - (2 + (x-4)/4 - (x-4)**2/64 + (x-4)**3/512)) == 0)
say('B derivs', [diff(f,x,k).subs(x,4) for k in range(4)] == [2, Rational(1,4), -Rational(1,32), Rational(3,256)])
say('B approx', abs(float(P.subs(x, 4.2)) - 2.049391) < 5e-7 and abs(math.sqrt(4.2) - 2.049390) < 5e-7)
say('B pieces', abs(0.2**3/512 - 0.0000156) < 1e-7 and abs(0.04/64 - 0.000625) < 1e-12)
# graph: P1 and P2 values sane
P1 = 2 + (x-4)/4; P2 = P1 - (x-4)**2/64
say('B graph window', all(0 <= float(e.subs(x,v)) <= 4 for e in [P1,P2] for v in [0,4,12]))
# Example C
P = 3 - (x-2) + 2*(x-2)**2 - 2*(x-2)**3
say('C coeffs', [diff(P,x,k).subs(x,2) for k in range(4)] == [3,-1,4,-12])
say('C P3(2.1)', abs(float(P.subs(x, Rational(21,10))) - 2.918) < 1e-12)
g = 5 - 2*x + 3*x**2 - Rational(2,3)*x**3
say('C(b) g2 g3', diff(g,x,2).subs(x,0) == 6 and diff(g,x,3).subs(x,0) == -4)
say('C check P3\'\'', expand(diff(P,x,2)) == expand(4 - 12*(x-2)))
# mistakes: cos P3
say('cos P3', expand(taylor(cos(x),0,3)) == 1 - x**2/2)
say('sin P8 = P7', expand(taylor(sin(x),0,8) - taylor(sin(x),0,7)) == 0)

# (a)
say('(a)', expand(taylor(exp(-x/2),0,3)) == expand(1 - x/2 + x**2/8 - x**3/48))
# (b)
say('(b)', expand(taylor(cos(3*x),0,4)) == expand(1 - Rational(9,2)*x**2 + Rational(27,8)*x**4))
# (c)
say('(c)', simplify(taylor(log(x),2,3) - (log(2) + (x-2)/2 - (x-2)**2/8 + (x-2)**3/24)) == 0)
# (d)
P = taylor(cbrt(x), 27, 2)
say('(d) P2', simplify(P - (3 + (x-27)/27 - (x-27)**2/2187)) == 0)
say('(d) value', abs(float(P.subs(x,28)) - 3.036580) < 5e-7 and abs(28**(1/3) - 3.036589) < 5e-7)
# (e)
P = 2 + 5*(x+1) - 3*(x+1)**2 + 3*(x+1)**3
say('(e) derivs', [diff(P,x,k).subs(x,-1) for k in range(4)] == [2,5,-6,18])
say('(e) value', P.subs(x, Rational(-4,5)) == Rational(2904,1000))
# (f)
P = 7 - 4*(x-3) + Rational(1,6)*(x-3)**2 + 5*(x-3)**4
say('(f)', [diff(P,x,k).subs(x,3) for k in range(5)] == [7,-4,Rational(1,3),0,120])
# (g)
say('(g)', expand(taylor(tan(x),0,3)) == x + x**3/3)
f = tan(x)
say('(g) f3 form', simplify(diff(f,x,3) - (2*sec(x)**4 + 4*sec(x)**2*tan(x)**2)) == 0)
# (h)
P = 90 - 6*t + Rational(8,10)/2*t**2
say('(h)', P.subs(t,2) == Rational(796,10))
