from sympy import (symbols, sin, cos, tan, cot, pi, sqrt, Rational as R, simplify, rad, N, solveset, Interval)
import math
x, a, b, t = symbols('x a b t', real=True)
I = Interval.Ropen(0, 2*pi)

def eq(p, q):
    return simplify(p - q) == 0 or abs(N(p - q, 30)) < 1e-25

def same(e1, e2, var=x):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(var, p))) < 1e-10 for p in pts)

def same2(e1, e2):
    return all(abs(N((e1 - e2).subs({a: p, b: q}))) < 1e-10 for p, q in [(0.3, 0.5), (1.0, -0.4), (2.2, 0.9), (4.1, 2.7)])

# formulas in the key idea
print("p2s", same2(sin(a)*sin(b), (cos(a - b) - cos(a + b))/2), same2(cos(a)*cos(b), (cos(a - b) + cos(a + b))/2),
      same2(sin(a)*cos(b), (sin(a + b) + sin(a - b))/2), same2(cos(a)*sin(b), (sin(a + b) - sin(a - b))/2))
print("s2p", same2(sin(a) + sin(b), 2*sin((a + b)/2)*cos((a - b)/2)), same2(sin(a) - sin(b), 2*cos((a + b)/2)*sin((a - b)/2)),
      same2(cos(a) + cos(b), 2*cos((a + b)/2)*cos((a - b)/2)), same2(cos(a) - cos(b), -2*sin((a + b)/2)*sin((a - b)/2)))
print("gold", same(sin(x)**2, (1 - cos(2*x))/2))
# Example A
print("A", same(6*cos(5*x)*sin(2*x), 3*sin(7*x) - 3*sin(3*x)), same(sin(4*x)*sin(9*x), cos(5*x)/2 - cos(13*x)/2),
      eq((6*cos(5*x)*sin(2*x)).subs(x, pi/6), R(-9, 2)), eq((3*sin(7*x) - 3*sin(3*x)).subs(x, pi/6), R(-9, 2)),
      eq((sin(4*x)*sin(9*x)).subs(x, pi/6), -sqrt(3)/2), eq((cos(5*x)/2 - cos(13*x)/2).subs(x, pi/6), -sqrt(3)/2))
# Example B
print("B", eq(sin(rad(75))*cos(rad(15)), (2 + sqrt(3))/4), eq(cos(rad(R(75, 2)))*cos(rad(R(15, 2))), (sqrt(3) + sqrt(2))/4),
      abs(math.sin(math.radians(75))*math.cos(math.radians(15)) - 0.9330) < 1e-4, abs(math.cos(math.radians(37.5))*math.cos(math.radians(7.5)) - 0.7866) < 1e-4)
# Example C
print("C", same((sin(6*x) + sin(2*x))/(sin(6*x) - sin(2*x)), tan(4*x)*cot(2*x)), eq(((sin(6*x) + sin(2*x))/(sin(6*x) - sin(2*x))).subs(x, pi/12), 3),
      eq((tan(4*x)*cot(2*x)).subs(x, pi/12), 3))
# Example D
print("D", same(cos(3*x) + cos(x), 2*cos(2*x)*cos(x)), solveset(cos(3*x) + cos(x), x, I) == {pi/4, pi/2, 3*pi/4, 5*pi/4, 3*pi/2, 7*pi/4})
# Practice
print("(a)", same(sin(6*x)*cos(4*x), sin(10*x)/2 + sin(2*x)/2))
print("(b)", same(4*sin(2*x)*sin(5*x), 2*cos(3*x) - 2*cos(7*x)))
print("(c)", eq(sin(rad(R(105, 2)))*sin(rad(R(15, 2))), (sqrt(2) - 1)/4))
print("(d)", same(cos(7*x) + cos(3*x), 2*cos(5*x)*cos(2*x)), same(sin(x) - sin(5*x), -2*cos(3*x)*sin(2*x)))
print("(e)", eq(cos(rad(75)) - cos(rad(15)), -sqrt(2)/2), eq(sin(rad(105)) + sin(rad(15)), sqrt(6)/2))
print("(f)", same(sin(3*x) + sin(x), 4*sin(x)*cos(x)**2))
print("(g)", solveset(sin(4*x) - sin(2*x), x, I) == {0, pi/6, pi/2, 5*pi/6, pi, 7*pi/6, 3*pi/2, 11*pi/6}, same(sin(4*x) - sin(2*x), 2*cos(3*x)*sin(x)))
y = sin(880*pi*t) + sin(888*pi*t)
prod = 2*cos(4*pi*t)*sin(884*pi*t)
# beats: count local maxima of the envelope |2cos(4 pi t)| per second = 4
env_peaks = [k/4 for k in range(0, 5)]  # |cos(4pi t)| = 1 at t = k/4
print("(h)", same(y, prod, t), all(abs(abs(math.cos(4*math.pi*p)) - 1) < 1e-12 for p in env_peaks),
      len([p for p in env_peaks if 0 <= p < 1]) == 4, (888 - 880)/2/2 == 2 and 444 - 440 == 4)
