from sympy import *
from mpmath import quad, mpf
import math
t = symbols('t', real=True)
def integrand(x, y): return sqrt(diff(x, t)**2 + diff(y, t)**2)
def L(x, y, a, b, pts=None):
    g = lambdify(t, integrand(x, y), 'mpmath')
    return float(quad(g, pts or [float(a), float(b)]))
# Example A
xA, yA = t**2, Rational(2,3)*t**3
print(abs(L(xA, yA, 0, 2*sqrt(2)) - 52/3) < 1e-9)
tp = symbols('tp', positive=True)
print(simplify(integrand(xA, yA).subs(t, tp) - 2*tp*sqrt(1 + tp**2)) == 0)
print(abs(float(yA.subs(t, 2*sqrt(2))) - 15.085) < 1e-3, abs(math.hypot(8, float(yA.subs(t, 2*sqrt(2)))) - 17.075) < 1e-3)
# Example B cycloid
xB, yB = 2*(t - sin(t)), 2*(1 - cos(t))
print(simplify(diff(xB, t)**2 + diff(yB, t)**2 - 16*sin(t/2)**2) == 0, abs(L(xB, yB, 0, 2*math.pi) - 16) < 1e-9)
# Example C ellipse
print(abs(L(3*cos(t), 2*sin(t), 0, 2*math.pi) - 15.865) < 5e-4, 4*math.pi < 15.865 < 6*math.pi)
# Practice
print(abs(L(5*t + 1, 12*t - 3, 0, 2) - 26) < 1e-9, math.hypot(10, 24) == 26)               # a
print(abs(L(3*cos(2*t), 3*sin(2*t), 0, math.pi/2) - 3*math.pi) < 1e-9)                     # b
print(abs(L(t**3/3, t**2/2, 0, 2*math.sqrt(2)) - 26/3) < 1e-9)                              # c
xd, yd = exp(t) + exp(-t), 2*t
print(simplify(diff(xd, t)**2 + diff(yd, t)**2 - (exp(t) + exp(-t))**2) == 0, abs(L(xd, yd, 0, 1) - (math.e - 1/math.e)) < 1e-9)  # d
print(abs(L(2*cos(t), sin(2*t), 0, 2*math.pi, [0, math.pi/2, math.pi, 3*math.pi/2, 2*math.pi]) - 12.194) < 5e-4)   # e
print(abs(L(2*cos(t), 2*sin(t), 0, 4*math.pi) - 8*math.pi) < 1e-9, abs(L(2*cos(t), 2*sin(t), 0, 2*math.pi) - 4*math.pi) < 1e-9)  # f
T = 20/4.9
print(abs(L(20*t, 20*t - Rational(49,10)*t**2, 0, T) - 93.697) < 5e-4, abs(20*T - 81.633) < 5e-4)   # g
