from sympy import (symbols, sin, cos, tan, csc, pi, sqrt, Rational as R, solveset, Interval, S,
                   simplify, Union, nsimplify, N, asin, acos)
import math
x = symbols('x', real=True)
I = Interval.Ropen(0, 2*pi)

def sols(eq):
    return solveset(eq, x, I)

def ineq(expr):
    return solveset(expr, x, I)

def general_ok(base_list, period, eq, extra_n=range(-3, 4)):
    # every member of the general family satisfies eq, and the family's members in [0,2pi) are exactly the solutions
    fam = sorted({float(N(b + n*period)) for b in base_list for n in extra_n})
    sat = all(abs(N(eq.subs(x, v))) < 1e-9 for v in fam)
    inI = sorted(v for v in fam if 0 <= v < 2*math.pi - 1e-12)
    true = sorted(float(N(s)) for s in sols(eq))
    return sat and len(inI) == len(true) and all(abs(a - b) < 1e-9 for a, b in zip(inI, true))

# Example A: 3cos x + sqrt3 = cos x
eA = 3*cos(x) + sqrt(3) - cos(x)
print("A", sols(eA) == {5*pi/6, 7*pi/6}, general_ok([5*pi/6, 7*pi/6], 2*pi, eA))
# Example B: sqrt3 tan x - 1 = 0
eB = sqrt(3)*tan(x) - 1
print("B", sols(eB) == {pi/6, 7*pi/6}, general_ok([pi/6], pi, eB))
# Example C: sin x = -0.38, 4 decimals
u = math.asin(0.38)
c1, c2 = math.pi + u, 2*math.pi - u
print("C", round(u, 4) == 0.3898, round(c1, 4) == 3.5314, round(c2, 4) == 5.8934,
      abs(math.sin(c1) + 0.38) < 1e-12, abs(math.sin(c2) + 0.38) < 1e-12, round(math.asin(-0.38), 4) == -0.3898)
# Example D: 2 sin x + 1 > 0 on [0, 2pi)
sD = ineq(2*sin(x) + 1 > 0)
print("D", sD == Union(Interval.Ropen(0, 7*pi/6), Interval.open(11*pi/6, 2*pi)),
      2*1 + 1 > 0, not (2*(-1) + 1 > 0), abs(math.sin(23*math.pi/12) - (-0.2588)) < 1e-3)
# graph points of Example A
print("graphA", simplify(cos(5*pi/6) + sqrt(3)/2) == 0, simplify(cos(7*pi/6) + sqrt(3)/2) == 0)

# Practice
print("(a)", sols(2*sin(x) + sqrt(2)) == {5*pi/4, 7*pi/4})
eb = 2*cos(x) - sqrt(2)
print("(b)", sols(eb) == {pi/4, 7*pi/4}, general_ok([pi/4, 7*pi/4], 2*pi, eb))
ec = tan(x) + 1
print("(c)", sols(ec) == {3*pi/4, 7*pi/4}, general_ok([3*pi/4], pi, ec))
print("(d)", sols(1/sin(x)*3 - 2*sqrt(2) - 1/sin(x)) == {pi/4, 3*pi/4}, simplify(3*sqrt(2) - 2*sqrt(2) - 1/sin(pi/4)) == 0)
print("(e)", sols(3*sin(x) + 5 - sin(x) - 2) == S.EmptySet)
v = math.acos(0.62)
print("(f)", round(v, 4) == 0.9021, round(math.pi - v, 4) == 2.2395, round(math.pi + v, 4) == 4.0436,
      abs(math.cos(math.pi - v) + 0.62) < 1e-12, abs(math.cos(math.pi + v) + 0.62) < 1e-12)
print("(g)", ineq(2*cos(x) + 1 <= 0) == Interval(2*pi/3, 4*pi/3))
print("(h)", ineq(5 + 2*cos(x) >= 6) == Union(Interval(0, pi/3), Interval.Ropen(5*pi/3, 2*pi)), 5 + 2*1 == 7, 5 + 2*(-1) == 3)
