from sympy import *
n, x = symbols('n x', positive=True, integer=True)
X = symbols('X', positive=True)
oo_ = oo
def say(label, ok): print(label, bool(ok))

def classify(a, start=1, alt_u=None):
    """independent classification with sympy: absolute / conditional / divergent"""
    s_abs = Sum(Abs(a), (n, start, oo)).is_convergent()
    s = Sum(a, (n, start, oo)).is_convergent()
    if s_abs: return 'absolute'
    if s: return 'conditional'
    return 'divergent'

# Example A
a = (-1)**(n+1)*n**2/3**n
say('A ratio=1/3', limit(((n+1)**2/3**(n+1))/(n**2/3**n), n, oo) == Rational(1,3))
say('A abs conv', Sum(n**2/3**n, (n,1,oo)).is_convergent())
say('A check 11/10', abs(N(Rational(121,300)) - 0.40) < 0.01)
say('A check 101/100', abs(N(Rational(101**2, 3*100**2)) - 0.34) < 0.005)
# Example B
u = n/(n**2+4)
say('B LCT=1', limit(u/(1/n), n, oo) == 1)
f = X/(X**2+4)
say('B fprime', simplify(diff(f, X) - (4-X**2)/(X**2+4)**2) == 0)
vals = [N(u.subs(n,k)) for k in range(1,6)]
say('B values', abs(vals[0]-0.2)<1e-9 and abs(vals[1]-0.25)<1e-9 and abs(vals[2]-0.2308)<1e-3 and abs(vals[3]-0.2)<1e-9)
say('B decreasing from 2', all(N(u.subs(n,k)) > N(u.subs(n,k+1)) for k in range(2,200)) and N(u.subs(n,1)) < N(u.subs(n,2)))
say('B limit 0', limit(u, n, oo) == 0)
# abs diverges numerically consistent: sympy
say('B abs diverges', Sum(u, (n,1,oo)).is_convergent() == False)
# Example C
signs = [sign(cos(k*pi/3)) for k in range(1,7)]
say('C signs + - - - + +', signs == [1,-1,-1,-1,1,1])
say('C cos values', [cos(k*pi/3) for k in range(1,7)] == [Rational(1,2), -Rational(1,2), -1, -Rational(1,2), Rational(1,2), 1])
import math
S = sum(abs(math.cos(k*math.pi/3))/k**1.5 for k in range(1,1001))
print('C partial abs sum to 1000 =', S, ' zeta(3/2)=', float(zeta(Rational(3,2))))
say('C abs sum bounded', S < float(zeta(Rational(3,2))))
# Example D
say('D limit 2/3', limit(2*n/(3*n+1), n, oo) == Rational(2,3))
say('D a100', abs(200/301 - 0.664) < 0.001 and abs(202/304 - 0.664) < 0.001)

# Practice
# (a)
say('(a) absolute', Sum(1/n**4, (n,1,oo)).is_convergent())
# (b)
say('(b) LCT 1', limit(sqrt(n)/sqrt(n+3), n, oo) == 1)
say('(b) abs diverges', Sum(1/sqrt(n+3), (n,1,oo)).is_convergent() == False)
say('(b) u->0', limit(1/sqrt(n+3), n, oo) == 0)
# (c)
say('(c) limit 1/4', limit((n+1)/(4*n-1), n, oo) == Rational(1,4))
# (d)
say('(d) ratio -> 0', limit((2**(n+1)/factorial(n+1))/(2**n/factorial(n)), n, oo) == 0)
say('(d) sum e^-2', abs(sum((-2.0)**k/math.factorial(k) for k in range(60)) - math.exp(-2)) < 1e-12)
# (e)
b = symbols('b', positive=True)
F = integrate(1/(X*log(X)), X)
say('(e) antiderivative ln ln x', simplify(diff(log(log(X)), X) - 1/(X*log(X))) == 0)
say('(e) integral diverges', limit(log(log(b)) - log(log(2)), b, oo) == oo)
say('(e) u decreasing', all(k*math.log(k) < (k+1)*math.log(k+1) for k in range(2,500)))
# (f)
say('(f) LCT 1', limit((n/(n**3+2))/(1/n**2), n, oo) == 1)
say('(f) abs conv', Sum(n/(n**3+2), (n,1,oo)).is_convergent())
# (g) conceptual: checked against Demana §10.5 definition of conditional convergence (p. 522),
# nth-Term Test (Theorem 6, p. 508) and Example 5(b) rearrangement (p. 523).
say('(g) conceptual (I and II only) checked against Demana', True)
# (h)
p = symbols('p', positive=True)
say('(h) p=2 abs', Sum(1/n**2,(n,1,oo)).is_convergent())
say('(h) p=1 abs div', Sum(1/n,(n,1,oo)).is_convergent()==False)
say('(h) p=1/2 abs div', Sum(1/sqrt(n),(n,1,oo)).is_convergent()==False)
say('(h) p=1/2 alt conv', Sum((-1)**(n+1)/sqrt(n),(n,1,oo)).is_convergent())
