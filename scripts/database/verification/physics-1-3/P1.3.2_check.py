# P1.3.2 Work - recompute every result from the problem statements.
import math
g = 9.8
def sf3(x, target, rel=0.005):
    return abs(x - target) <= rel * abs(target)
def W(F, d, theta_deg):
    return F * d * math.cos(math.radians(theta_deg))
def area(xs, Fs):  # trapezoid rule on piecewise-linear F(x) given by vertices
    return sum((xs[i+1]-xs[i]) * (Fs[i]+Fs[i+1]) / 2 for i in range(len(xs)-1))

# Ex A: 40 N at 30 deg over 12 m
print("Ex A", sf3(W(40, 12, 30), 416), sf3(40*math.cos(math.radians(30)), 34.6), abs(40*math.sin(math.radians(30)) - 20) < 1e-9)
# Ex B: push +300, friction -300, normal/gravity 0, mg = 196
print("Ex B", abs(W(60, 5, 0) - 300) < 1e-9 and abs(W(60, 5, 180) + 300) < 1e-9 and abs(W(196, 5, 90)) < 1e-9 and 20*g == 196)
# Ex C: incline 25 deg, 3.0 m, 2.0 kg; angle between gravity and d = 65 deg
WgC = W(2.0*g, 3.0, 65)
h = 3.0*math.sin(math.radians(25))
print("Ex C", sf3(WgC, 24.8), sf3(h, 1.27), abs(WgC - 2.0*g*h) < 1e-9)
# Ex D: F-x graph vertices (0,0) (2,8) (5,8) (6,0)
print("Ex D", abs(area([0, 2, 5, 6], [0, 8, 8, 0]) - 36) < 1e-12 and 0.5*(6+3)*8 == 36)

# Practice
print("(a)", W(25, 4.0, 0) == 100)
print("(b)", sf3(W(50, 8.0, 35), 328))
print("(c)", abs(W(3.0*g, 6.0, 90)) < 1e-9)
print("(d)", abs(W(0.50*g, 2.0, 180) + 9.8) < 1e-9)
We = W(1.2*g, 2.5, 70)
print("(e)", sf3(We, 10.1), abs(We - 1.2*g*2.5*math.sin(math.radians(20))) < 1e-9, sf3(2.5*math.sin(math.radians(20)), 0.855))
# (f) F = 6 on [0,3], F = 6 - 3(x-3) on [3,6]; integrate numerically
import numpy as np
x = np.linspace(0, 6, 600001)
F = np.where(x <= 3, 6, 6 - 3*(x - 3))
Wf = np.trapezoid(F, x) if hasattr(np, "trapezoid") else np.trapz(F, x)
print("(f)", abs(Wf - 22.5) < 1e-4, 6 - 3*(5 - 3) == 0, 6 - 3*(6 - 3) == -3)
# (g) half force, triple distance
Fv, dv, th = 37.0, 4.2, 12.0
print("(g)", abs(W(Fv/2, 3*dv, th) / W(Fv, dv, th) - 1.5) < 1e-12)
# (h) conceptual: gravity perpendicular to velocity in circular orbit -> W = 0 (checked against CED 3.2: W = F d cos theta)
print("(h)", abs(W(1e4, 1.0, 90)) < 1e-9)
