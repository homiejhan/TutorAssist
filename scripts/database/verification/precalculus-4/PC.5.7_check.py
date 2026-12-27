from sympy import (symbols, sin, cos, tan, csc, cot, pi, sqrt, Rational as R, simplify, rad, N, acos, asin)
import math
x = symbols('x', real=True)

def eq(p, q):
    return simplify(p - q) == 0 or abs(N(p - q, 30)) < 1e-25

def same(e1, e2):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(x, p))) < 1e-10 for p in pts)

print("formulas", same(sin(x)**2, (1 - cos(2*x))/2), same(cos(x)**2, (1 + cos(2*x))/2), same(tan(x)**2, (1 - cos(2*x))/(1 + cos(2*x))),
      same(tan(x/2), (1 - cos(x))/sin(x)), same(tan(x/2), sin(x)/(1 + cos(x))))
# Example A
f = 4*sin(x)**2
print("A", same(f, 2 - 2*cos(2*x)), eq(f.subs(x, 0), 0), eq(f.subs(x, pi/2), 4), eq((2 - 2*cos(2*x)).subs(x, pi/2), 4))
# Example B
print("B", same(sin(x)**2*cos(x)**2, R(1, 8) - R(1, 8)*cos(4*x)), eq((sin(x)**2*cos(x)**2).subs(x, pi/4), R(1, 4)))
# Example C
print("C", eq(cos(7*pi/8), -sqrt(2 + sqrt(2))/2), eq(tan(pi/8), sqrt(2) - 1), abs(-math.sqrt(2 + math.sqrt(2))/2 - math.cos(math.radians(157.5))) < 1e-12)
# Example D: cos a = -7/25, pi < a < 3pi/2
a = pi + acos(R(7, 25))
print("D", eq(cos(a), R(-7, 25)), N(a) > N(pi) and N(a) < N(3*pi/2), eq(sin(a/2), R(4, 5)), eq(cos(a/2), R(-3, 5)), eq(tan(a/2), R(-4, 3)),
      eq(sin(a), R(-24, 25)))
# mistakes
print("mistakes", same(cos(3*x)**2, (1 + cos(6*x))/2), same(((1 + cos(2*x))/2)**2, (1 + 2*cos(2*x) + cos(2*x)**2)/4))
# Practice
print("(a)", same(10*sin(x)**2, 5 - 5*cos(2*x)))
print("(b)", same(cos(x/2)**4, R(3, 8) + R(1, 2)*cos(x) + R(1, 8)*cos(2*x)))
print("(c)", eq(sin(rad(165)), sqrt(2 - sqrt(3))/2))
print("(d)", eq(tan(rad(105)), -2 - sqrt(3)))
a = 2*pi - asin(R(3, 5))
print("(e)", eq(sin(a), R(-3, 5)), eq(cos(a), R(4, 5)), eq(sin(a/2), sqrt(10)/10), eq(cos(a/2), -3*sqrt(10)/10), eq(tan(a/2), R(-1, 3)))
print("(f)", same(tan(x/2), csc(x) - cot(x)))
t1 = pi + acos(R(1, 3)); t2 = 3*pi + acos(R(1, 3))
print("(g)", eq(cos(t1), R(-1, 3)), eq(cos(t2), R(-1, 3)), N(t1) < N(3*pi/2), N(t2) < N(7*pi/2), eq(sin(t1/2), sqrt(6)/3), eq(sin(t2/2), -sqrt(6)/3))
t = symbols('t')
P = 120*sin(120*pi*t)**2
Pr = 60 - 60*cos(240*pi*t)
print("(h)", all(abs(N((P - Pr).subs(t, v))) < 1e-9 for v in [0.001, 0.0037, 0.02, 0.5]), eq(Pr.subs(t, R(1, 240)), 120), eq(Pr.subs(t, 0), 0),
      eq(2*pi/(240*pi), R(1, 120)))
