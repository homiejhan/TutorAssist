from sympy import (symbols, sin, cos, tan, pi, sqrt, Rational as R, simplify, N, solveset, Interval, atan, rad)
import math
x, t = symbols('x t', real=True)
I = Interval.Ropen(0, 2*pi)

def same(e1, e2, var=x, tol=1e-10):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(var, p))) < tol for p in pts)

def phase(a, b):
    # independent: R and phi from atan2 (angle of the point (a,b))
    return math.hypot(a, b), math.atan2(b, a)

# key identity
a_, b_ = 3.7, -1.2
Rr, ph = phase(a_, b_)
print("identity", all(abs(a_*math.cos(v) + b_*math.sin(v) - Rr*math.cos(v - ph)) < 1e-12 for v in [0.1, 1.3, 2.9, 4.4]))
# Example A
Rr, ph = phase(math.sqrt(2), math.sqrt(6))
print("A", abs(Rr - 2*math.sqrt(2)) < 1e-12, abs(ph - math.pi/3) < 1e-12, same(sqrt(2)*cos(x) + sqrt(6)*sin(x), 2*sqrt(2)*cos(x - pi/3)))
# Example B
Rr, ph = phase(-7, 24)
print("B", Rr == 25, round(ph, 4) == 1.8546, round(math.atan(24/7), 4) == 1.2870, round(math.atan(24/-7), 4) == -1.2870,
      abs(25*math.cos(1.8546) + 7) < 1e-3, abs(25*math.sin(1.8546) - 24) < 1e-3)
# Example C
f = 2*cos(2*x) - 2*sin(2*x)
Rr, ph = phase(2, -2)
xs = [k*2*math.pi/100000 for k in range(100000)]
fv = [2*math.cos(2*v) - 2*math.sin(2*v) for v in xs]
mx = max(fv)
maxima = sorted({round(xs[i], 3) for i in range(len(xs)) if abs(fv[i] - mx) < 1e-9})
print("C", abs(Rr - 2*math.sqrt(2)) < 1e-12, abs(ph + math.pi/4) < 1e-12, same(f, 2*sqrt(2)*cos(2*(x + pi/8))),
      abs(mx - 2*math.sqrt(2)) < 1e-6, all(any(abs(m - target) < 2e-3 for m in maxima) for target in [7*math.pi/8, 15*math.pi/8]),
      simplify(f.subs(x, 0) - 2) == 0, simplify(f.subs(x, 7*pi/8) - 2*sqrt(2)) == 0)
# Example D
print("D", same(sqrt(3)*cos(x) - sin(x), 2*cos(x + pi/6)), sorted(float(N(v)) for v in solveset(sqrt(3)*cos(x) - sin(x) - sqrt(2), x, I)) == sorted([float(N(pi/12)), float(N(19*pi/12))]),  # sympy returns an unsimplified form; compare numerically
     
      abs(math.sqrt(3)*math.cos(math.pi/12) - math.sin(math.pi/12) - math.sqrt(2)) < 1e-12)
# mistakes
print("mistakes", math.hypot(3, 4) == 5, same(cos(2*x + pi/4), cos(2*(x + pi/8))))
# Practice
Rr, ph = phase(5, 5*math.sqrt(3)); print("(a)", abs(Rr - 10) < 1e-12, abs(ph - math.pi/3) < 1e-12, same(5*cos(x) + 5*sqrt(3)*sin(x), 10*cos(x - pi/3)))
Rr, ph = phase(-2, -2); print("(b)", abs(Rr - 2*math.sqrt(2)) < 1e-12, abs((ph % (2*math.pi)) - 5*math.pi/4) < 1e-12, same(-2*cos(x) - 2*sin(x), 2*sqrt(2)*cos(x - 5*pi/4)))
Rr, ph = phase(20, -21); print("(c)", Rr == 29, round(ph, 4) == -0.8098, round(ph % (2*math.pi), 4) == 5.4734,
      same(20*cos(x) - 21*sin(x), 29*cos(x + 0.8097835725701669), tol=1e-9))
Rr, ph = phase(-1, math.sqrt(3)); print("(d)", abs(Rr - 2) < 1e-12, abs(ph - 2*math.pi/3) < 1e-12, simplify((-cos(x) + sqrt(3)*sin(x)).subs(x, 2*pi/3) - 2) == 0)
Rr, ph = phase(math.sqrt(3), 1); print("(e)", abs(Rr - 2) < 1e-12, abs(ph - math.pi/6) < 1e-12, same(sqrt(3)*cos(3*x) + sin(3*x), 2*cos(3*(x - pi/18))),
      abs(2*math.pi/3 - 2*math.pi/3) < 1e-12)
print("(f)", same(6*cos(x + pi/4), 3*sqrt(2)*cos(x) - 3*sqrt(2)*sin(x)))
print("(g)", solveset(cos(x) + sqrt(3)*sin(x) - 1, x, I) == {0, 2*pi/3})
# (h) new numbers: 5cos(500t) + 12sin(500t)
Rr, ph = phase(5, 12)
period = 2*math.pi/500
tt = [k*period/200000 for k in range(1, 200000)]
pv = [5*math.cos(500*s) + 12*math.sin(500*s) for s in tt]
first_max_t = tt[max(range(len(pv)), key=lambda i: pv[i])]  # one period only, so this is the first maximum
print("(h)", Rr == 13, round(ph, 4) == 1.1760, round(1.1760/500, 5) == 0.00235, abs(first_max_t - ph/500) < 1e-7,
      abs(max(pv) - 13) < 1e-7, same(5*cos(500*t) + 12*sin(500*t), 13*cos(500*t - atan(R(12, 5))), var=t))
