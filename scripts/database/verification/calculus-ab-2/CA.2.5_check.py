from sympy import *
x, h = symbols('x h', real=True)

def rl(f, a):
    q = (f.subs(x, a + h) - f.subs(x, a)) / h
    return limit(q, h, 0, '+'), limit(q, h, 0, '-')

def pw_rl(left, right, a, at_left=True):
    fa = (left if at_left else right).subs(x, a)
    R = limit((right.subs(x, a + h) - fa) / h, h, 0, '+')
    L = limit((left.subs(x, a + h) - fa) / h, h, 0, '-')
    return L, R

# real cube root / real powers for negative h
def rpow(u, p, q):  # u^(p/q) real, q odd
    return sign(u)**p * Abs(u)**Rational(p, q)

out = []
# Example A
out.append(rl(Abs(x - 1) + 2, 1) == (1, -1))
g = rpow(x, 2, 3)
out.append(rl(g, 0) == (oo, -oo))
k = rpow(x - 2, 1, 3)
out.append(rl(k, 2) == (oo, oo))
out.append(limit(Abs(x - 1) + 2, x, 1) == 2 and limit(g, x, 0) == 0 and limit(k, x, 2) == 0)
# Example B: x^2 (x<1), 2x+1 (x>=1)
L, R = x**2, 2*x + 1
out.append(R.subs(x, 1) == 3 and limit(L, x, 1, '-') == 1)
out.append(limit((L.subs(x, 1 + h) - 3) / h, h, 0, '-') == oo)
out.append(diff(L, x).subs(x, 1) == 2 and diff(R, x) == 2)
out.append(expand((1 + h)**2 - 3) == -2 + 2*h + h**2)
# Example C: x^2+1 (x<=1), 2x (x>1)
out.append(pw_rl(x**2 + 1, 2*x, 1) == (2, 2) and limit(2*x, x, 1, '+') == 2)
out.append(factor(x**2 + 1 - 2*x) == (x - 1)**2)
# Example D
a, b = symbols('a b')
sol = solve([Eq(a*4 + 1, 2*b - 3), Eq(limit((a*(2 + h)**2 + 1 - (4*a + 1)) / h, h, 0), b)], [a, b])
out.append(sol == {a: 1, b: 4})
# Practice (a): pieces |x+2| on [-4,1), 1+cbrt(x-3) on [1,5]
p1 = Abs(x + 2); p2 = 1 + rpow(x - 3, 1, 3)
out.append(rl(p1, -2) == (1, -1))
out.append(limit(p1, x, 1, '-') == 3 and abs(float(p2.subs(x, 1)) - (-0.26)) < 0.005)
out.append(rl(p2, 3) == (oo, oo))
# (b) cusp
out.append(rl(3 + rpow(x + 1, 2, 3), -1) == (oo, -oo))
# (c) vertical tangent
out.append(rl(rpow(x, 3, 5), 0) == (oo, oo))
# (d)
out.append(rl(Abs(x**2 - 4), 2) == (4, -4))
# (e)
L, R = x**2 - 2*x, 4*x - 9
out.append(R.subs(x, 3) == 3 and limit(L, x, 3) == 3 and pw_rl(L, R, 3, at_left=False) == (4, 4))
# (f)
L, R = 3 - x, x**2 + 1
out.append(R.subs(x, 1) == 2 and limit(L, x, 1) == 2 and pw_rl(L, R, 1, at_left=False) == (-1, 2))
# (g)
kk, m = symbols('k m')
sol = solve([Eq(kk, m + 2), Eq(limit((kk*(1 + h)**2 - kk) / h, h, 0), m)], [kk, m])
out.append(sol == {kk: -2, m: -4})
# (h) (i) false via |x|; (ii) contrapositive of Theorem 1 (checked against Demana-Calc §3.2 Theorem 1); (iii) true
out.append(limit(Abs(x), x, 0) == 0 and rl(Abs(x), 0) == (1, -1))
for i, v in enumerate(out, 1):
    print(i, bool(v))
