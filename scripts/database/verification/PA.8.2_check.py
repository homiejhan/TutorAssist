# PA.8.2 Evaluating Algebraic Expressions — every value recomputed with sympy from the expression and the given values.
# Method checked against Holt-A1 §1-1 p. 7 (substitute, then simplify) and Jacobs Ch. 1 L. 7 p. 40 (order of operations).
import sympy as sp
from sympy import Rational as R
x, y, z, a, b, c, t, m, n, p, q, r, s, l, w, h, F = sp.symbols("x y z a b c t m n p q r s l w h F")
ev = lambda e, **v: sp.nsimplify(e.subs({sp.Symbol(k): val for k, val in v.items()}))
# Example A
print(ev(3*x**2 - 2*y + 10/z, x=4, y=5, z=2) == 43)
# Example B
print(ev(2*x + 3*y, x=-6, y=2) == -6, ev(x - 4*y, x=-6, y=2) == -14, ev(x**2 + y, x=-6, y=2) == 38, ev((x - y)**2, x=-6, y=2) == 64)
# Example C
print(ev(R(1, 2)*a*b - c/4, a=R(3, 4), b=-8, c=-3) == R(-9, 4), ev(R(5, 2)*t - t**2, t=R(12, 10)) == R(156, 100))
# Example D
print(ev(48 - 32*t, t=2) == -16, ev(R(5, 9)*(F - 32), F=-4) == -20, ev(48 - 32*t, t=1) == 16, R(9, 5)*(-20) + 32 == -4)
# Key idea: Jacobs shot put
print(ev(25 - 32*t, t=R(1, 2)) == 9, ev(25 - 32*t, t=1) == -7)

# Practice
print(ev(4*a - b, a=5, b=3) == 17, ev(a*b + 7, a=5, b=3) == 22, ev(a**2 - 2*b, a=5, b=3) == 19, ev((a + b)/4, a=5, b=3) == 2)
print(ev(3*x + 10, x=-4) == -2, ev(x**2, x=-4) == 16, ev(-x**2, x=-4) == -16, ev(2 - x, x=-4) == 6)
print(ev(2*m - 3*n, m=-2, n=5) == -19, ev(m**2*n, m=-2, n=5) == 20, ev((n - m)**2, m=-2, n=5) == 49, ev(n**2 + 4*m, m=-2, n=5) == 17)
print(ev(p*q, p=R(2, 3), q=R(-3, 4)) == R(-1, 2), ev(p + q, p=R(2, 3), q=R(-3, 4)) == R(-1, 12), ev(6*p - 4*q, p=R(2, 3), q=R(-3, 4)) == 7)
print(ev(r*s + 2, r=R(3, 2), s=R(-3, 5)) == R(11, 10), ev(r**2 - s, r=R(3, 2), s=R(-3, 5)) == R(285, 100), ev(s/r, r=R(3, 2), s=R(-3, 5)) == R(-2, 5))
print(ev(2*l + 2*w, l=R(15, 2), w=4) == 23, ev(R(1, 2)*b*h, b=10, h=R(36, 10)) == 18)
print(ev(56 - 32*t, t=1) == 24, ev(56 - 32*t, t=3) == -40)
print(ev(R(5, 9)*(F - 32), F=14) == -10, ev(R(5, 9)*(F - 32), F=-13) == -25, R(9, 5)*(-25) + 32 == -13)
