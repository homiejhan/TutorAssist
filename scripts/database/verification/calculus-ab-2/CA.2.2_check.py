from sympy import *
x, h, a = symbols('x h a')

def d_h(f, p):
    return limit((f.subs(x, p + h) - f.subs(x, p)) / h, h, 0)

def d_x(f, p):
    return limit((f - f.subs(x, p)) / (x - p), x, p)

def line(f, p, m):
    return expand(f.subs(x, p) + m * (x - p))

out = []
# Example A
f = x**2 - 6*x + 5
out.append(f.subs(x, 4) == -3 and expand(f.subs(x, 4 + h)) == expand(-3 + 2*h + h**2))
out.append(d_h(f, 4) == 2 and line(f, 4, 2) == 2*x - 11)
out.append(factor(f - (2*x - 11)) == (x - 4)**2)
# Example B
f = x**3
out.append(d_x(f, -1) == 3 and expand((x + 1)*(x**2 - x + 1)) == x**3 + 1)
out.append(line(f, -1, 3) == 3*x + 2 and line(f, -1, Rational(-1, 3)) == -x/3 - Rational(4, 3))
# Example C
g = 4*x - x**2
out.append(g.subs(x, 2) == 4 and d_h(g, 2) == 0 and expand(g.subs(x, 2 + h)) == 4 - h**2)
# Example D
out.append(limit(((3 + h)**4 - 81) / h, h, 0) == 108 and diff(x**4, x).subs(x, 3) == 108
           and expand((3 + h)**4 - 81) == expand(108*h + 54*h**2 + 12*h**3 + h**4))
out.append(limit((cbrt(x) - 2) / (x - 8), x, 8) == Rational(1, 12))
out.append(abs(((3.001)**4 - 81) / 0.001 - 108.05) < 0.01)
# Practice
out.append(d_h(3*x**2 + x, -1) == -5)                                     # (a)
out.append(d_x(2 / x, 4) == Rational(-1, 8)
           and simplify((2/x - Rational(1, 2)) / (x - 4) + 1/(2*x)) == 0) # (b)
f = x**3 - x                                                              # (c)
out.append(d_h(f, 2) == 11 and line(f, 2, 11) == 11*x - 16)
f = sqrt(x)                                                               # (d)
out.append(d_h(f, 9) == Rational(1, 6) and line(f, 9, Rational(1, 6)) == x/6 + Rational(3, 2)
           and line(f, 9, -6) == -6*x + 57)
f = x**2 - 4*x                                                            # (e)
fa = limit((f.subs(x, a + h) - f.subs(x, a)) / h, h, 0)
out.append(simplify(fa - (2*a - 4)) == 0 and solve(Eq(fa, 2), a) == [3] and f.subs(x, 3) == -3)
out.append(limit((sqrt(16 + h) - 4) / h, h, 0) == Rational(1, 8))         # (f)
out.append(limit((1/(5 + h) - Rational(1, 5)) / h, h, 0) == Rational(-1, 25))  # (g)
# (h) tangent y = -2x + 11 at x = 4
f4 = -2*4 + 11
out.append(f4 == 3 and expand(f4 + Rational(1, 2)*(x - 4)) == x/2 + 1)
for i, v in enumerate(out, 1):
    print(i, bool(v))
