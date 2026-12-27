from sympy import *
x, h, t = symbols('x h t')

def dq_limit(f, a, var=x):
    return limit((f.subs(var, a + h) - f.subs(var, a)) / h, h, 0)

def avg(f, a, b, var=x):
    return (f.subs(var, b) - f.subs(var, a)) / (b - a)

out = []
# Key idea picture: y = x^2/2 at P(2,2); secants to x=4 (slope 3), x=3 (slope 2.5); tangent slope 2, line y = 2x-2
f = x**2 / 2
out.append(avg(f, 2, 4) == 3)
out.append(avg(f, 2, 3) == Rational(5, 2))
out.append(dq_limit(f, 2) == 2 and f.subs(x, 2) == 2 and (2*2 - 2) == 2)
# Example A
f = x**3 - 2*x
out.append(avg(f, 1, 3) == 11)
out.append(simplify(11*x - 12 - (f.subs(x, 1) + 11*(x - 1))) == 0 and 11*3 - 12 == f.subs(x, 3))
# Example B
s = 64*t - 16*t**2
q = simplify((s.subs(t, 1 + h) - s.subs(t, 1)) / h)
out.append(simplify(q - (32 - 16*h)) == 0)
tab = {0.5: 24, 0.1: 30.4, 0.01: 31.84, -0.01: 32.16, -0.1: 33.6}
out.append(all(abs(float(q.subs(h, k)) - v) < 1e-9 for k, v in tab.items()))
out.append(dq_limit(s, 1, t) == 32)
# Example C
f = 4 / x
out.append(simplify((f.subs(x, 2 + h) - 2) / h - (-2 / (2 + h))) == 0)
out.append(dq_limit(f, 2) == -1)
out.append(abs(float((f.subs(x, 2.01) - 2) / 0.01) - (-0.995)) < 1e-3)
# Example D
g = sqrt(x)
out.append(dq_limit(g, 4) == Rational(1, 4))
out.append(abs(float((sqrt(4.01) - 2) / 0.01) - 0.2498) < 1e-4)
# Practice
out.append(avg(x**2 - 4*x + 1, -1, 2) == -3)                      # (a)
out.append(avg(sqrt(x), 4, 9) == Rational(1, 5))                   # (b)
T = {0: 40, 5: 52, 10: 58, 20: 66}
out.append(Rational(T[20] - T[5], 15) == Rational(14, 15) and round(14/15, 2) == 0.93)  # (c)
f = x**2 + 3*x                                                     # (d)
out.append(simplify((f.subs(x, 2 + h) - f.subs(x, 2)) / h - (7 + h)) == 0 and dq_limit(f, 2) == 7)
out.append(dq_limit(6 / x, 3) == Rational(-2, 3))                  # (e)
out.append(dq_limit(sqrt(x + 5), 4) == Rational(1, 6))             # (f)
s = 5*t**2 + 2*t                                                   # (g)
out.append(avg(s, 2, 3, t) == 27 and dq_limit(s, 2, t) == 22
           and simplify((s.subs(t, 2 + h) - s.subs(t, 2)) / h - (22 + 5*h)) == 0)
f = x**3                                                           # (h)
optA = (f.subs(x, 2.1) - 8) / 0.1
optB = avg(f, 0, 2)
optC = limit(((2 + h)**3 - 8) / h, h, 0)
out.append(optC == 12 and abs(optA - 12) > 0.1 and optB != 12
           and simplify(((2 + h)**3 - 8) / h - (12 + 6*h + h**2)) == 0)
for i, v in enumerate(out, 1):
    print(i, bool(v))
