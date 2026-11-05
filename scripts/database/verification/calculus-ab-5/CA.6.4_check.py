from sympy import *
k, n = symbols('k n', positive=True, integer=True)
x = symbols('x', real=True)
def lim_sum(expr):  # limit of a Riemann-sum expression in k, n
    return limit(summation(expr, (k, 1, n)), n, oo)
# Example A
print(sum(Rational(j, 2)**2 * Rational(1, 2) for j in range(1, 5)) == Rational(15, 4))
# Example B: limit equals both integrals
e = sqrt(1 + 3*k/n) * 3/n
import math
num = sum(math.sqrt(1 + 3*j/4000) * 3/4000 for j in range(1, 4001))
print(abs(num - N(integrate(sqrt(x), (x, 1, 4)))) < 1e-3, simplify(integrate(sqrt(x), (x, 1, 4)) - integrate(sqrt(1 + x), (x, 0, 3))) == 0)
# Example C: limit of right sums equals the integral
eC = ((2 + 3*k/n)**3 - (2 + 3*k/n)) * 3/n
print(simplify(lim_sum(eC) - integrate(x**3 - x, (x, 2, 5))) == 0)
# Example D
eD = (6*k/n + 1) * 3/n
S = simplify(summation(eD, (k, 1, n)))
print(simplify(S - (9*(n + 1)/n + 3)) == 0, limit(S, n, oo) == 12, integrate(2*x + 1, (x, 0, 3)) == 12)
# (a)
print(sum(2*j - 1 for j in range(1, 6)) == 25, sum(3*j for j in range(1, 11)) == sum(range(3, 31, 3)))
# (b)
print(sum(Rational(1, 2) / (1 + Rational(j - 1, 2)) for j in range(1, 5)) == Rational(77, 60))
# (c)
print(simplify(lim_sum((2 + 4*k/n)**2 * 4/n) - integrate(x**2, (x, 2, 6))) == 0)
# (d) numeric limit vs integral
m = 20000
print(abs(sum(math.cos(math.pi*j/m) * math.pi/m for j in range(1, m + 1)) - integrate(cos(x), (x, 0, pi))) < 1e-3)
# (e) midpoint and left choices both approach the integral of x^2 - 5x on [-1, 4]
I = integrate(x**2 - 5*x, (x, -1, 4))
c = -1 + 5*k/n
print(simplify(lim_sum((c**2 - 5*c) * 5/n) - I) == 0, simplify(lim_sum(((c - 5/(2*n))**2 - 5*(c - 5/(2*n))) * 5/n) - I) == 0)
# (f)
m = 20000
print(abs(sum(math.log(1 + 3*j/m) * 3/m for j in range(1, m + 1)) - float(integrate(log(x), (x, 1, 4)))) < 1e-3)
# (g)
Sg = simplify(summation((6*k/n) * 2/n, (k, 1, n)))
print(simplify(Sg - 6*(n + 1)/n) == 0, limit(Sg, n, oo) == 6, integrate(3*x, (x, 0, 2)) == 6)
# (h)
L = lim_sum((1 + 2*k/n)**3 * 2/n)
opts = [integrate(x**3, (x, 0, 2)), integrate(x**3, (x, 1, 3)), integrate((1 + x)**3, (x, 0, 2)), integrate((1 + x)**3, (x, 1, 3))]
print([o == L for o in opts] == [False, True, True, False])
