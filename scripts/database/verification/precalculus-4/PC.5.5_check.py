from sympy import (symbols, sin, cos, tan, pi, sqrt, Rational as R, simplify, rad, N, solveset, Interval,
                   expand_trig, asin, acos, atan)
import math
x, a, b = symbols('x a b', real=True)
I = Interval.Ropen(0, 2*pi)

def eq(p, q):
    # symbolic, else 30-digit numeric (sympy cannot simplify e.g. cos50 cos10 - sin50 sin10)
    return simplify(p - q) == 0 or abs(N(p - q, 30)) < 1e-25

def same(e1, e2, var=x):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(var, p))) < 1e-10 for p in pts)

# formulas themselves
print("formulas", eq(expand_trig(sin(a + b)), sin(a)*cos(b) + cos(a)*sin(b)), eq(expand_trig(cos(a - b)), cos(a)*cos(b) + sin(a)*sin(b)),
      all(abs(N((tan(a + b) - (tan(a) + tan(b))/(1 - tan(a)*tan(b))).subs({a: p, b: q}))) < 1e-10 for p, q in [(0.3, 0.5), (1.0, -0.4), (2.2, 0.9)]),
      all(abs(N((tan(a - b) - (tan(a) - tan(b))/(1 + tan(a)*tan(b))).subs({a: p, b: q}))) < 1e-10 for p, q in [(0.3, 0.5), (1.0, -0.4), (2.2, 0.9)]))
# gold box: sin30+sin60
print("gold", eq(sin(rad(90)), 1), abs(N(sin(rad(30)) + sin(rad(60))) - 1.366) < 1e-3)
# Example A
print("A", eq(sin(rad(105)), (sqrt(6) + sqrt(2))/4), eq(cos(rad(50))*cos(rad(10)) - sin(rad(50))*sin(rad(10)), R(1, 2)),
      abs(N((sqrt(6) + sqrt(2))/4) - 0.9659) < 1e-4)
# Example B
print("B", eq(tan(pi/12), 2 - sqrt(3)), eq((sqrt(3) - 1)/(sqrt(3) + 1), 2 - sqrt(3)))
# Example C: alpha in QII with sin 3/5; beta in QIII with cos -12/13
al = pi - asin(R(3, 5)); be = pi + acos(R(12, 13))
print("C", eq(cos(be), R(-12, 13)), eq(cos(al), R(-4, 5)), eq(sin(be), R(-5, 13)), eq(sin(al + be), R(-16, 65)), eq(cos(al + be), R(63, 65)),
      N(sin(al + be)) < 0 and N(cos(al + be)) > 0)
# Example D
eD = cos(x + pi/6) - cos(x - pi/6)
print("D", same(eD, -sin(x)), solveset(eD - 1, x, I) == {3*pi/2}, eq(cos(5*pi/3) - cos(4*pi/3), 1))
# Practice
print("(a)", eq(sin(rad(15)), (sqrt(6) - sqrt(2))/4))
print("(b)", eq(cos(11*pi/12), -(sqrt(6) + sqrt(2))/4))
print("(c)", eq(tan(rad(75)), 2 + sqrt(3)))
print("(d)", eq(sin(rad(100))*cos(rad(40)) - cos(rad(100))*sin(rad(40)), sqrt(3)/2),
      eq((tan(rad(50)) + tan(rad(10)))/(1 - tan(rad(50))*tan(rad(10))), sqrt(3)))
al = pi + asin(R(8, 17)); be = pi - atan(R(3, 4))
print("(e)", eq(sin(al), R(-8, 17)), eq(tan(be), R(-3, 4)), eq(cos(al - be), R(36, 85)), eq(tan(al + be), R(-13, 84)))
print("(f)", same(cos(3*pi/2 - x), -sin(x)))
lhs = sin(a - b)/(cos(a)*cos(b)); rhs = tan(a) - tan(b)
print("(g)", all(abs(N((lhs - rhs).subs({a: p, b: q}))) < 1e-10 for p, q in [(0.3, 0.5), (1.0, -0.4), (2.2, 0.9), (4.0, 2.5)]))
eh = sin(x + pi/4) - sin(x - pi/4)
print("(h)", same(eh, sqrt(2)*cos(x)), solveset(eh - 1, x, I) == {pi/4, 7*pi/4})
