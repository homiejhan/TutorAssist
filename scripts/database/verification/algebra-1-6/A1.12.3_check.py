"""A1.12.3 Solving Quadratic Equations by Using Square Roots — every equation solved from its statement."""
from sympy import symbols, Rational, solve, Eq, sqrt, simplify, N

x, t = symbols('x t', real=True)

def sols(eq, v=x):
    return sorted(solve(eq, v))

def same(a, b):
    return simplify(a - b) == 0

def approx(e, p):
    return round(float(N(e)), p)

# Example A
print(sols(Eq(x**2, 49)) == [-7, 7], sols(Eq(x**2 + 8, 8)) == [0], sols(Eq(x**2, -25)) == [])
# Example B
print(sols(Eq(5*x**2 - 45, 0)) == [-3, 3])
sB = sols(Eq(4*x**2 - 7, 0))
print(same(sB[1], sqrt(7)/2), approx(sB[1], 2) == 1.32, approx(sqrt(7), 4) == 2.6458)
# Example C
print(sols(Eq((x - 4)**2, 25)) == [-1, 9])
sC = sols(Eq((x + 1)**2, 12))
print(same(sC[1], -1 + 2*sqrt(3)), same(sC[0], -1 - 2*sqrt(3)), approx(sC[1], 2) == 2.46, approx(sC[0], 2) == -4.46, approx(2*sqrt(3), 3) == 3.464)
# Example D
sD = [s for s in solve(Eq(0, -16*t**2 + 200), t) if s > 0]
print(same(sD[0]**2, Rational(25, 2)), approx(sD[0], 2) == 3.54)
# mistakes: 4x^2 - 25 = 0 -> ±5/2
print(sols(Eq(4*x**2 - 25, 0)) == [-Rational(5, 2), Rational(5, 2)], sols(Eq(x**2, -4)) == [])

# Practice
print(sols(Eq(x**2, 144)) == [-12, 12])                                   # (a)
print(sols(Eq(x**2, -9)) == [])                                            # (b)
print(sols(Eq(3*x**2 - 48, 0)) == [-4, 4])                                 # (c)
sd = sols(Eq(2*x**2 - 5, 0))
print(same(sd[1], sqrt(10)/2), approx(sd[1], 2) == 1.58)                   # (d)
print(sols(Eq((x + 3)**2, 49)) == [-10, 4])                                # (e)
sf = sols(Eq((x - 2)**2, 18))
print(same(sf[1], 2 + 3*sqrt(2)), same(sf[0], 2 - 3*sqrt(2)), approx(sf[1], 2) == 6.24, approx(sf[0], 2) == -2.24, approx(3*sqrt(2), 3) == 4.243)  # (f)
print(len(sols(Eq(x**2, 50))) == 2, len(sols(Eq((x - 1)**2, 0))) == 1, len(sols(Eq(2*x**2 + 6, 0))) == 0)  # (g)
sh = [s for s in solve(Eq(0, -16*t**2 + 150), t) if s > 0]
print(same(sh[0]**2, Rational(150, 16)), approx(sh[0], 2) == 3.06, float(Rational(150, 16)) == 9.375)  # (h)
