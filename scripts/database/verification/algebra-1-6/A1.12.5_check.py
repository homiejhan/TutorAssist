"""A1.12.5 The Quadratic Formula — every equation solved from its statement; radicals compared exactly."""
from sympy import symbols, Rational, solve, Eq, sqrt, simplify, N, factor

x, t = symbols('x t', real=True)

def sols(eq, v=x):
    return sorted(solve(eq, v))

def same(a, b):
    return simplify(a - b) == 0

def ap(e, p):
    return round(float(N(e)), p)

# Example A
print(sols(Eq(3*x**2 + 5*x - 2, 0)) == [-2, Rational(1, 3)], factor(3*x**2 + 5*x - 2) == (x + 2)*(3*x - 1))
# Example B
sB = sols(Eq(x**2, 4*x + 1))
print(same(sB[1], 2 + sqrt(5)), same(sB[0], 2 - sqrt(5)), ap(sB[1], 2) == 4.24, ap(sB[0], 2) == -0.24)
# Example C
sC = sols(Eq(2*x**2 - 6*x + 3, 0))
print(same(sC[1], (3 + sqrt(3))/2), same(sC[0], (3 - sqrt(3))/2), ap(sC[1], 2) == 2.37)
# Example D
print(sols(Eq(x**2 - 49, 0)) == [-7, 7], sols(Eq(x**2 + 3*x - 28, 0)) == [-7, 4])
sD = sols(Eq(3*x**2 + 2*x - 4, 0))
print(same(sD[1], (-1 + sqrt(13))/3), same(sD[0], (-1 - sqrt(13))/3))
sD2 = sols(Eq(-16*t**2 + 40*t + 6, 0), t)
print(same(sD2[1], (5 + sqrt(31))/4), ap(sD2[1], 2) == 2.64, ap(sD2[0], 2) == -0.14, ap(sqrt(31), 3) == 5.568)

# Practice
print(sols(Eq(x**2 + 5*x + 4, 0)) == [-4, -1])                                                 # (a)
print(sols(Eq(2*x**2 - 7*x + 3, 0)) == [Rational(1, 2), 3])                                     # (b)
sc = sols(Eq(x**2 - 6*x + 7, 0))
print(same(sc[1], 3 + sqrt(2)), same(sc[0], 3 - sqrt(2)), ap(sc[1], 2) == 4.41, ap(sc[0], 2) == 1.59)  # (c)
sd = sols(Eq(3*x**2, 2*x + 2))
print(same(sd[1], (1 + sqrt(7))/3), same(sd[0], (1 - sqrt(7))/3), ap(sd[1], 2) == 1.22, ap(sd[0], 2) == -0.55)  # (d)
print(sols(Eq(4*x**2 + 4*x + 1, 0)) == [-Rational(1, 2)])                                       # (e)
print(sols(Eq(x**2 - 81, 0)) == [-9, 9], sols(Eq(x**2 - 2*x - 15, 0)) == [-3, 5])               # (f)(i)(ii)
sf = sols(Eq(x**2 + 4*x - 2, 0))
print(same(sf[1], -2 + sqrt(6)), same(sf[0], -2 - sqrt(6)), ap(sf[1], 2) == 0.45, ap(sf[0], 2) == -4.45)  # (f)(iii)
sg = sols(Eq(-16*t**2 + 24*t + 20, 0), t)
print(same(sg[1], (3 + sqrt(29))/4), ap(sg[1], 2) == 2.10, ap(sg[0], 2) == -0.60, ap(sqrt(29), 3) == 5.385)  # (g)
