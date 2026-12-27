from sympy import *
x = symbols('x', positive=True)
def ys(f, a, b, n): return [f.subs(x, a + Rational(b - a, n) * k) for k in range(n + 1)]
def trap(f, a, b, n):
    y = ys(f, a, b, n); h = Rational(b - a, n)
    return h / 2 * (y[0] + 2 * sum(y[1:-1]) + y[-1])
def L(f, a, b, n): h = Rational(b - a, n); return h * sum(ys(f, a, b, n)[:-1])
def R(f, a, b, n): h = Rational(b - a, n); return h * sum(ys(f, a, b, n)[1:])
def trap_tab(t, y): return sum(Rational(1, 2) * (y[k] + y[k+1]) * (t[k+1] - t[k]) for k in range(len(t) - 1))
# Example A
f = sqrt(x)
TA = trap(f, 0, 4, 4)
print(simplify(TA - (2 + sqrt(2) + sqrt(3))) == 0, abs(float(TA) - 5.146) < 5e-4)
print(simplify((L(f, 0, 4, 4) + R(f, 0, 4, 4)) / 2 - TA) == 0, TA < integrate(f, (x, 0, 4)) == Rational(16, 3))
print(diff(f, x, 2).subs(x, 1) < 0)
# Example B
print(trap_tab([0, 3, 5, 10, 12], [18, 24, 22, 15, 11]) == Rational(455, 2))
# Example C
g = 2**x
print(L(g, 0, 3, 3) == 7, R(g, 0, 3, 3) == 14, trap(g, 0, 3, 3) == Rational(21, 2))
A = integrate(g, (x, 0, 3))
print(simplify(A - 7/log(2)) == 0, 7 < A < Rational(21, 2) < 14, abs(float(A) - 10.10) < 0.005)
# (a), (b)
h = x**3
print(trap(h, 0, 2, 4) == Rational(17, 4), integrate(h, (x, 0, 2)) == 4, diff(h, x, 2).subs(x, 1) > 0)
# (c)
k = 6 / x
print(L(k, 1, 4, 3) == 11, R(k, 1, 4, 3) == Rational(13, 2), trap(k, 1, 4, 3) == Rational(35, 4))
print(trap(k, 1, 4, 3) == (L(k, 1, 4, 3) + R(k, 1, 4, 3)) / 2)
# (d)
print(trap_tab([0, 1, 3, 6, 8], [Rational(4, 10), Rational(8, 10), 1, Rational(6, 10), Rational(2, 10)]) == Rational(28, 5))
# (e)
print(trap_tab([0, 2, 4, 6, 8, 10], [Rational(30, 10), Rational(34, 10), Rational(41, 10), Rational(45, 10), Rational(44, 10), Rational(38, 10)]) == Rational(396, 10))
# (f) test with an increasing concave-down function, sqrt(x+1) on [0,4]
m = sqrt(x + 1); Am = integrate(m, (x, 0, 4))
print(N(L(m, 0, 4, 4)) < N(trap(m, 0, 4, 4)) < N(Am) < N(R(m, 0, 4, 4)))
# (g)
l = 3*x + 1
print(trap(l, 0, 4, 2) == 28, integrate(l, (x, 0, 4)) == 28)
