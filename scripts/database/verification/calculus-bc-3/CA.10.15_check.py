from sympy import *
import math
x = symbols('x')
n, k = symbols('n k', integer=True, nonnegative=True)
X = symbols('X', positive=True)
def say(label, ok): print(label, bool(ok))
def taylor(f, a, N):
    return sum(diff(f, x, j).subs(x, a)/factorial(j)*(x-a)**j for j in range(N+1))
def ratio(term, var=k):
    return limit(simplify(term.subs(var, var+1)/term), var, oo)

# table: series of the five functions (sympy series vs stated general terms, 8 terms)
gt = {
 '1/(1-x)': (1/(1-x), lambda j: x**j, range(0,10)),
 'e^x': (exp(x), lambda j: x**j/factorial(j), range(0,10)),
 'sin': (sin(x), lambda j: (-1)**j*x**(2*j+1)/factorial(2*j+1), range(0,5)),
 'cos': (cos(x), lambda j: (-1)**j*x**(2*j)/factorial(2*j), range(0,5)),
 'ln(1+x)': (log(1+x), lambda j: (-1)**(j-1)*x**j/j, range(1,10)),
}
for name,(f,g,rg) in gt.items():
    ser = series(f, x, 0, 10).removeO()
    say('table '+name, expand(ser - sum(g(j) for j in rg)) == 0)
# intervals: ratio + endpoints
say('ln(1+x) x=1 conv, x=-1 div', Sum((-1)**(n-1)/n,(n,1,oo)).is_convergent() and Sum(-1/n,(n,1,oo)).is_convergent()==False)

# Example A
f = 2**x
say('A derivs', all(simplify(diff(f,x,j).subs(x,0) - log(2)**j) == 0 for j in range(6)))
say('A series', expand(series(f,x,0,6).removeO() - sum(log(2)**j*x**j/factorial(j) for j in range(6))) == 0)
say('A ratio 0', ratio(log(2)**k*X**k/factorial(k)) == 0)
# Example B
f = log(x)
say('B deriv formula', all(simplify(diff(f,x,j) - (-1)**(j-1)*factorial(j-1)*x**(-j)) == 0 for j in range(1,7)))
say('B series', expand(taylor(f,1,6) - sum((-1)**(j-1)*(x-1)**j/j for j in range(1,7))) == 0)
say('B ratio', ratio(X**k/k) == X)
say('B endpoints', Sum((-1)**(k-1)/k,(k,1,oo)).is_convergent() and Sum(-1/k,(k,1,oo)).is_convergent()==False)
# Example C
s1 = sum(3**j/math.factorial(j) for j in range(10))
s2 = sum((-1)**j*(math.pi/3)**(2*j+1)/math.factorial(2*j+1) for j in range(5))
s3 = sum((-1)**(j-1)/(j*2**j) for j in range(1,13))
print('   C partial sums:', s1, s2, s3)
say('C e^3', Sum(3**n/factorial(n),(n,0,oo)).doit() == exp(3))
say('C sin pi/3', abs(s2 - math.sqrt(3)/2) < 1e-6 and abs(s2-0.866025) < 5e-7)
say('C ln1.5', abs(s3 - 0.405459) < 5e-7 and abs(math.log(1.5) - 0.405465) < 5e-7)
say('C s1 20.0634', abs(s1 - 20.0634) < 5e-5 and abs(math.exp(3) - 20.0855) < 5e-5)
# Example D
c = lambda j: Rational(j+1, 3**j)
say('D derivs', [c(j)*factorial(j) for j in range(4)] == [1, Rational(2,3), Rational(2,3), Rational(8,9)])
say('D formula', all(c(j)*factorial(j) == (j+1)*factorial(j)/Integer(3)**j for j in range(8)))
say('D ratio', simplify(ratio((k+1)*X**k/3**k) - X/3) == 0)
say('D first terms', [c(j) for j in range(4)] == [1, Rational(2,3), Rational(1,3), Rational(4,27)])

# (a)
f = exp(x/3)
say('(a) series', expand(series(f,x,0,6).removeO() - sum(x**j/(3**j*factorial(j)) for j in range(6))) == 0)
say('(a) terms', [Rational(1,3**j)/factorial(j) for j in range(4)] == [1, Rational(1,3), Rational(1,18), Rational(1,162)])
# (b)
f = 1/x
say('(b) series', expand(taylor(f,2,6) - sum((-1)**j*(x-2)**j/2**(j+1) for j in range(7))) == 0)
say('(b) ratio', simplify(ratio(X**k/2**(k+1)) - X/2) == 0)
# (c)
f = cos(x)
say('(c) series', expand(taylor(f,pi/2,9) - sum((-1)**(j+1)*(x-pi/2)**(2*j+1)/factorial(2*j+1) for j in range(5))) == 0)
say('(c) identity', simplify(-sin(x-pi/2) - cos(x)) == 0)
# (d)(e)(f)
say('(d)', Sum(2**n/factorial(n),(n,0,oo)).doit() == exp(2))
se = sum((-1)**j*math.pi**(2*j)/(4**j*math.factorial(2*j)) for j in range(30))
say('(e) = 0', abs(se) < 1e-12)
sf = sum((-1)**(j-1)*0.2**j/j for j in range(1,60))
say('(f) ln 1.2', abs(sf - math.log(1.2)) < 1e-12 and abs(math.log(1.2) - 0.1823) < 5e-5)
# (g)
say('(g) coeffs', all(Rational((-1)**j*math.factorial(j), 2**j)/factorial(j) == Rational((-1)**j, 2**j) for j in range(8)))
say('(g) f = 2/(2+x)', expand(series(2/(2+x),x,0,8).removeO() - sum((-x/2)**j for j in range(8))) == 0)
# (h)
say('(h) terms grow', limit(2**n/n, n, oo) == oo and [2**k/Integer(k) for k in range(1,5)] == [2, 2, Rational(8,3), 4])
say('(h) ln3 = -ln(1-2/3)', simplify(-log(1 + Rational(-2,3)) - log(3)) == 0 and -1 < Rational(-2,3) <= 1 and not (2 <= 1))
