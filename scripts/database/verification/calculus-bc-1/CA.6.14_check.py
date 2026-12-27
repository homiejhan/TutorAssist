from sympy import *
x = symbols('x')

def pf_ok(expr, claimed):
    return simplify(apart(expr, x) - claimed) == 0

def anti_ok(F, f):
    return simplify(diff(F, x) - f) == 0

# Example A
fA = (5*x - 1)/(x**2 - x - 2)
print(pf_ok(fA, 3/(x - 2) + 2/(x + 1)), anti_ok(3*log(x - 2) + 2*log(x + 1), fA))
# Example B
fB = (x + 4)/(2*x**2 + x)
print(pf_ok(fB, 4/x - 7/(2*x + 1)))
vB = integrate(fB, (x, 1, 2))
print(simplify(vB - (4*log(2) - Rational(7, 2)*log(Rational(5, 3)))) == 0, abs(float(vB) - 0.9847) < 1e-4)
# Example C
fC = (x**3 - x + 3)/(x**2 + x - 2)
q, r = div(x**3 - x + 3, x**2 + x - 2, x)
print(q == x - 1, r == 2*x + 1, anti_ok(x**2/2 - x + log(x + 2) + log(x - 1), fC))
# Example D
fD = (x**2 + 5*x - 2)/(x**3 - x)
print(pf_ok(fD, 2/x + 2/(x - 1) - 3/(x + 1)))
# Practice
print(pf_ok((x + 7)/(x**2 - x - 6), 2/(x - 3) - 1/(x + 2)))                                   # a
print(anti_ok(log(x - 2) - log(x + 4), 6/(x**2 + 2*x - 8)))                                    # b
print(anti_ok(Rational(3, 2)*log(2*x + 1) + 2*log(x - 2), (7*x - 4)/(2*x**2 - 3*x - 2)))       # c
vd = integrate((x + 1)/(x**2 - x), (x, 2, 4))
print(simplify(vd - log(Rational(9, 2))) == 0, abs(float(vd) - 1.504) < 1e-3)                  # d
print(anti_ok(2*x + 4*log(x - 1) - 3*log(x - 2), (2*x**2 - 5*x - 1)/(x**2 - 3*x + 2)))         # e
print(anti_ok(log(x) + 2*log(x - 2) + log(x + 2), (4*x**2 + 2*x - 4)/(x**3 - 4*x)))            # f
yg = log(4*(x - 1)/(x + 2))
print(anti_ok(yg, 3/(x**2 + x - 2)), simplify(yg.subs(x, 2)) == 0)                             # g
# h: (i) proper & factors; (ii) improper and division; (iii) numerator = derivative, no real roots
print(degree(x + 5, x) < 2 and factor(x**2 + x - 2) == (x - 1)*(x + 2),
      div(x**3, x**2 - 4, x) == (x, 4*x),
      diff(x**2 - 4*x + 5, x) == 2*x - 4 and discriminant(x**2 - 4*x + 5, x) == 16 - 20 and discriminant(x**2 - 4*x + 5, x) < 0,
      anti_ok(log(x**2 - 4*x + 5), (2*x - 4)/(x**2 - 4*x + 5)))                 # h
