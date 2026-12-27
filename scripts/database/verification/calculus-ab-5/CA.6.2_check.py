from sympy import *
from fractions import Fraction as F
x = symbols('x')
def ram(f, a, b, n, kind):
    dx = Rational(b - a, n)
    pts = {'L': [a + k*dx for k in range(n)], 'R': [a + (k+1)*dx for k in range(n)],
           'M': [a + (k + Rational(1, 2))*dx for k in range(n)]}[kind]
    return dx * sum(f.subs(x, p) for p in pts)
def tab_sum(ts, vs, kind):
    w = [b - a for a, b in zip(ts, ts[1:])]
    h = vs[:-1] if kind == 'L' else vs[1:]
    return sum(F(a) * F(b) for a, b in zip(h, w))
# Example A
f = 9 - x**2
print(ram(f, 0, 3, 3, 'L') == 22, ram(f, 0, 3, 3, 'R') == 13, ram(f, 0, 3, 3, 'M') == Rational(73, 4))
print(integrate(f, (x, 0, 3)) == 18, all(diff(f, x).subs(x, s) < 0 for s in [0.1, 1, 2.9]))
# Example B
ts, vs = [0, 2, 5, 9, 12], [4, 10, 13, 9, 6]
print(tab_sum(ts, vs, 'L') == 117, tab_sum(ts, vs, 'R') == 113)
# Example C
R = {0: 20, 1: 24, 2: 30, 3: 32, 4: 31, 5: 27, 6: 22}
print(2 * (R[1] + R[3] + R[5]) == 166)
# Practice (a)-(c)
g = x**2 / 2 + 1
print(ram(g, 0, 4, 4, 'L') == 11, ram(g, 0, 4, 4, 'R') == 19)
print(ram(g, 0, 4, 4, 'M') == Rational(29, 2))
print(integrate(g, (x, 0, 4)) == Rational(44, 3), ram(g, 0, 4, 4, 'L') < Rational(44, 3) < ram(g, 0, 4, 4, 'R'))
# (d)
h = x**2 / 4
print(ram(h, 0, 6, 3, 'R') == 28, integrate(h, (x, 0, 6)) < 28)
# (e)
print(tab_sum([0, 1, 3, 4, 8], [12, 11, 8, 7, 5], 'R') == 54)
# (f)
V = {0: 0, 2: 5, 4: 9, 6: 12, 8: 14, 10: 13, 12: 10}
print(4 * (V[2] + V[6] + V[10]) == 120)
# (g) decreasing test function: R < A < L
k = 1 / x
print(ram(k, 1, 5, 4, 'R') < integrate(k, (x, 1, 5)) < ram(k, 1, 5, 4, 'L'))
