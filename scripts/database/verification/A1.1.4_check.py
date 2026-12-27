"""A1.1.4 Simplifying Algebraic Expressions — recompute every simplification with sympy."""
from sympy import symbols, expand, simplify, Rational as R

a, b, x, y, m, n, t, p, q = symbols('a b x y m n t p q')

def same(e1, e2):
    return simplify(expand(e1) - expand(e2)) == 0

# Key idea / gold box
print(same(2*(1 + x), 2 + 2*x) and not same(2*(1 + x), 2*x + 1))
print(same(5*x - x, 4*x) and same((10*x - 6)/2, 5*x - 3))
print(same(-(x + 2), -x - 2) and same(-2*(3*p - q), -6*p + 2*q))
# Example A
eA = 7*a - 3*b + 2 - 4*a + 8*b - 9
print(same(eA, 3*a + 5*b - 7) and eA.subs({a: 1, b: 1}) == 1)
# Example B
eB = R(2,3)*x + 5 - R(1,6)*x - (2*x - 3)
print(same(eB, -R(3,2)*x + 8) and eB.subs(x, 6) == -1 and R(2,3) - R(1,6) - 2 == -R(3,2))
# Example C
eC = 5*(2*x - 3*(x - 4)) - 7*x
print(same(eC, -12*x + 60) and eC.subs(x, 1) == 48)
# Example D
eD = (9*y - 6)/3 + 2*(y + 1)
print(same(eD, 5*y) and eD.subs(y, 2) == 10)
# Common mistakes
print(same(R(2,3)*x - R(1,6)*x, R(1,2)*x))

# Practice
e = 8*y - 3 + 2*y - 10;                  print(same(e, 10*y - 13) and e.subs(y, 1) == -3)
e = 5*a**2 - 2*a + a**2 - 6*a + 4;       print(same(e, 6*a**2 - 8*a + 4) and e.subs(a, 1) == 2)
e = 3*(2*x + 5) - 4*x;                   print(same(e, 2*x + 15) and e.subs(x, 1) == 17)
e = -(4*m - 7*n) + 3*m - 2*n;            print(same(e, -m + 5*n) and e.subs({m: 1, n: 1}) == 4)
e = R(3,4)*t - R(1,2) + R(5,8)*t + 2;    print(same(e, R(11,8)*t + R(3,2)) and e.subs(t, 8) == R(25,2))
e = -2*(3*p - q) + 4*(p + 2*q);          print(same(e, -2*p + 10*q) and e.subs({p: 1, q: 1}) == 8)
e = 6 - 2*(3*x - (x + 5));               print(same(e, -4*x + 16) and e.subs(x, 1) == 12)
e = (2*x + 3) + (4*x - 1) + (x + 7);     print(same(e, 7*x + 9) and e.subs(x, 5) == 44 and 13 + 19 + 12 == 44)
print([(2*x+3).subs(x,5), (4*x-1).subs(x,5), (x+7).subs(x,5)] == [13, 19, 12])
