from sympy import (symbols, sin, cos, tan, sec, pi, sqrt, Rational as R, simplify, rad, N, solveset, Interval,
                   atan, acos, asin)
import math
x = symbols('x', real=True)
I = Interval.Ropen(0, 2*pi)

def eq(p, q):
    return simplify(p - q) == 0 or abs(N(p - q, 30)) < 1e-25

def same(e1, e2):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(x, p))) < 1e-10 for p in pts)

# formulas
print("formulas", same(sin(2*x), 2*sin(x)*cos(x)), same(cos(2*x), cos(x)**2 - sin(x)**2), same(cos(2*x), 2*cos(x)**2 - 1),
      same(cos(2*x), 1 - 2*sin(x)**2), same(tan(2*x), 2*tan(x)/(1 - tan(x)**2)))
print("gold", eq(sin(rad(60)), sqrt(3)/2), eq(2*sin(rad(30)), 1))
# Example A: tan = -2, QIV -> theta = -atan(2)
t = -atan(2)
print("A", eq(tan(t), -2), N(cos(t)) > 0, eq(sin(2*t), R(-4, 5)), eq(cos(2*t), R(-3, 5)), eq(tan(2*t), R(4, 3)),
      N(sin(2*t)) < 0 and N(cos(2*t)) < 0)
# Example B
print("B", eq(1 - 2*sin(pi/8)**2, sqrt(2)/2), eq(2*tan(rad(75))/(1 - tan(rad(75))**2), -sqrt(3)/3),
      abs(math.sin(math.pi/8) - 0.3827) < 1e-4, abs(2*math.tan(math.radians(75))/(1 - math.tan(math.radians(75))**2) + 0.5774) < 1e-4)
# Example C
print("C", same(sin(3*x), 3*sin(x) - 4*sin(x)**3), eq(3*R(1, 2) - 4*R(1, 8), 1))
# Example D
print("D", solveset(cos(2*x) - cos(x), x, I) == {0, 2*pi/3, 4*pi/3})
# mistakes example: sin 2x = sin x keeps 0 and pi
print("mistake", {0, pi}.issubset(solveset(sin(2*x) - sin(x), x, I)))
# Practice
t = pi + atan(R(3, 4))
print("(a)", eq(tan(t), R(3, 4)), eq(sin(2*t), R(24, 25)), eq(cos(2*t), R(7, 25)), eq(tan(2*t), R(24, 7)))
t = pi - acos(R(1, 3))
print("(b)", eq(sec(t), -3), N(sin(t)) > 0, eq(sin(2*t), -4*sqrt(2)/9), eq(cos(2*t), R(-7, 9)), eq(tan(2*t), 4*sqrt(2)/7))
print("(c)", eq(cos(pi/12)**2 - sin(pi/12)**2, sqrt(3)/2), eq(4*sin(rad(R(45, 2)))*cos(rad(R(45, 2))), sqrt(2)))
print("(d)", same(sin(2*x)/(1 + cos(2*x)), tan(x)))
print("(e)", same((sin(x) + cos(x))**2, 1 + sin(2*x)))
print("(f)", same(cos(x)**4 - sin(x)**4, cos(2*x)))
print("(g)", solveset(sin(2*x) + sqrt(3)*cos(x), x, I) == {pi/2, 4*pi/3, 3*pi/2, 5*pi/3})
th = symbols('th')
d = 40*sin(th)*cos(th)
angles10 = [a for a in range(1, 90) if abs(N(d.subs(th, rad(a))) - 10) < 1e-9]
print("(h)", abs(2*14**2/9.8 - 40) < 1e-9, same(d.subs(th, x), 20*sin(2*x)), eq(d.subs(th, rad(45)), 20),
      max(range(1, 90), key=lambda a: float(N(d.subs(th, rad(a))))) == 45, angles10 == [15, 75])
