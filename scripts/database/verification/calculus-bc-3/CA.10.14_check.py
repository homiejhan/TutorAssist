from sympy import *
import math
n = symbols('n', positive=True, integer=True)
x = symbols('x', real=True)
X = symbols('X', positive=True)   # stands for |x - a|
def say(label, ok): print(label, bool(ok))
def ratio(term):   # term as function of n and X (= |x-a| or |x|), positive
    return limit(simplify(term.subs(n, n+1)/term), n, oo)
def conv(expr, start=1):
    return Sum(expr, (n, start, oo)).is_convergent()

# Example A
L = ratio(X**n/(n*3**n))
say('A L=X/3', simplify(L - X/3) == 0)
say('A x=5 diverges', conv(1/n) == False)
say('A x=-1 converges', conv((-1)**n/n) and simplify(((-3)**n/(n*3**n)) - (-1)**n/n) == 0)
say('A interval [-1,5)', 2-3 == -1 and 2+3 == 5)
# Example B
L = ratio(2**n*X**n/factorial(n+1))
say('B L=0', L == 0)
say('B ratio expr', simplify((2**(n+1)*X**(n+1)/factorial(n+2))/(2**n*X**n/factorial(n+1)) - 2*X/(n+2)) == 0)
# Example C
L = ratio(factorial(n)*X**n/5**n)
say('C L=oo', L == oo)
# Example D
L = ratio(X**n/n**2)
say('D L=X', L == X)
say('D endpoints', conv(1/n**2) and conv((-1)**n/n**2) and conv(1/n**2))
say('D x=1.1 diverges', limit(Rational(12,10)**n/n**2, n, oo) == oo)
say('D center 1/2 R 1/2', solve(Eq(2*x-1, 1), x) == [1] and solve(Eq(2*x-1, -1), x) == [0])

# (a)
say('(a) L=X', ratio(X**n/sqrt(n)) == X)
say('(a) endpoints', conv(1/sqrt(n)) == False and conv((-1)**n/sqrt(n)))
# (b)
say('(b) L=X/4', ratio(X**n/4**n) == X/4)
say('(b) endpoints diverge', limit((-1)**n, n, oo) is not S.Zero)
# (c)
say('(c) L=X/5', simplify(ratio(X**n/(n*5**n)) - X/5) == 0)
say('(c) x=3', simplify((-1)**n*5**n/(n*5**n) - (-1)**n/n) == 0 and conv((-1)**n/n))
say('(c) x=-7', simplify((-1)**n*(-5)**n/(n*5**n) - 1/n) == 0 and conv(1/n) == False)
# (d)
say('(d) L=0', ratio(n**2*X**n/factorial(n)) == 0)
say('(d) ratio expr', simplify(((n+1)**2/factorial(n+1))/(n**2/factorial(n)) - (n+1)/n**2) == 0)
# (e)
say('(e) L=oo', ratio(n**n*X**n) == oo)
# (f)
say('(f) L', ratio(X**n/n**2) == X)
say('(f) endpoints', solve(Eq(3*x-2,1),x) == [1] and solve(Eq(3*x-2,-1),x) == [Rational(1,3)])
# (g)
Y = symbols('Y', positive=True)  # Y = x^2
say('(g) L = x^2/9', simplify(ratio(Y**n/(9**n*(n+1))) - Y/9) == 0)
say('(g) endpoints', conv((-1)**n/(n+1), 0) and simplify((3**2)**n/9**n) == 1)
say('(g) abs diverges at endpoints (conditional)', conv(1/(n+1), 0) == False)
# (h)
say('(h) distances', abs(4-1) == 3 and abs(-3-1) == 4 and abs(-1-1) == 2 and abs(6-1) == 5)
