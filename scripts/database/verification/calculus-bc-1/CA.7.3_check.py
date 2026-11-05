from fractions import Fraction as Fr
import math
from sympy import symbols, Function, dsolve, Eq, exp, sqrt, diff, simplify, N
def euler(F, x, y, dx, n):
    pts = [(x, y)]
    for _ in range(n):
        y = y + F(x, y)*dx
        x = x + dx
        pts.append((x, y))
    return pts
close = lambda a, b, tol=1e-9: abs(float(a) - float(b)) < tol
# Example A
pA = euler(lambda x, y: x*y, Fr(1), Fr(2), Fr(1, 10), 3)
print(pA[1] == (Fr(11,10), Fr(22,10)), pA[2] == (Fr(12,10), Fr(2442,1000)), pA[3][1] == Fr(273504, 100000))
X = symbols('x'); Y = Function('y')
sA = dsolve(Eq(Y(X).diff(X), X*Y(X)), Y(X), ics={Y(1): 2}).rhs
print(simplify(sA - 2*exp((X**2 - 1)/2)) == 0, close(sA.subs(X, 1.3), 2.824, 1e-3), float(pA[3][1]) < float(sA.subs(X, 1.3)))
# Example B
pB = euler(lambda x, y: -x/y, Fr(0), Fr(2), Fr(1, 2), 2)
print(pB[1] == (Fr(1,2), Fr(2)), pB[2] == (Fr(1), Fr(15,8)), math.sqrt(3) < 1.875)
# concavity formula for B: y'' = -(y - x y')/y^2 with y' = -x/y
x, y = symbols('x y', positive=True)
ypp = -(y - x*(-x/y))/y**2
print(simplify(ypp + (y + x**2/y)/y**2) == 0)
# Example C
pC = euler(lambda x, y: x**2 - y, Fr(1), Fr(2), Fr(-1, 2), 2)
print(pC[1] == (Fr(1,2), Fr(5,2)), pC[2] == (Fr(0), Fr(29,8)))
# Practice
print(euler(lambda x, y: 2*x + y, Fr(0), Fr(1), Fr(1,2), 1)[-1][1] == Fr(3,2))              # a
pb = euler(lambda x, y: y - x, Fr(0), Fr(2), Fr(1,4), 2)
print(pb[1] == (Fr(1,4), Fr(5,2)), pb[2][1] == Fr(49,16))                                    # b (3.0625)
pc = euler(lambda x, y: 2*y - x, Fr(1), Fr(1), Fr(1,10), 3)
print([p[1] for p in pc] == [Fr(1), Fr(11,10), Fr(121,100), Fr(1332,1000)])                 # c
pd = euler(lambda x, y: 1 - x*y, Fr(2), Fr(1), Fr(-1,2), 2)
print(pd[1] == (Fr(3,2), Fr(3,2)), pd[2] == (Fr(1), Fr(17,8)))                               # d
# e: y'' = 4y - 2x - 1 ; exact solution concave up on [1,1.3]
sC = dsolve(Eq(Y(X).diff(X), 2*Y(X) - X), Y(X), ics={Y(1): 1}).rhs
print(simplify(diff(sC, X, 2) - (4*sC - 2*X - 1)) == 0,
      all(float(diff(sC, X, 2).subs(X, 1 + k*0.03)) > 0 for k in range(11)),
      float(sC.subs(X, 1.3)) > 1.332)                                                         # e
# f
sb = dsolve(Eq(Y(X).diff(X), Y(X) - X), Y(X), ics={Y(0): 2}).rhs
ex = float(sb.subs(X, 0.5))
one = float(euler(lambda x, y: y - x, 0, 2, 0.5, 1)[-1][1])
print(simplify(sb - (X + 1 + exp(X))) == 0, one == 3.0, close(ex, 3.1487, 1e-4),
      abs(ex - 3.0625) < abs(ex - one), close(ex - one, 0.149, 1e-3), close(ex - 3.0625, 0.086, 1e-3))   # f
# g
pg = euler(lambda t, T: -Fr(1,10)*(T - 20), Fr(0), Fr(90), Fr(2), 2)
exact_g = 20 + 70*math.exp(-0.4)
print(pg[1][1] == 76, pg[2][1] == Fr(648,10), close(exact_g, 66.9, 0.05), float(pg[2][1]) < exact_g)   # g
