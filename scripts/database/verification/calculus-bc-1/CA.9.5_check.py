from sympy import *
from mpmath import quad, sqrt as ms, exp as me, sin as msin, cos as mcos, log as mlog, pi as mpi
import math
t = symbols('t', real=True)
# Example A
rA = Matrix([t**2 - 4*t, t**3/3 - t]); vA = rA.diff(t)
print(vA == Matrix([2*t - 4, t**2 - 1]), vA.subs(t, 1) == Matrix([-2, 0]))
print(all(vA[0].subs(t, s) < 0 and vA[1].subs(t, s) > 0 for s in [1.01, 1.5, 1.99]) and vA[0].subs(t, 2.01) > 0 and vA[1].subs(t, 0.99) < 0)
print(solve(vA[0], t) == [2], vA[1].subs(t, 2) == 3)
print(rA.subs(t, 3) - rA.subs(t, 0) == Matrix([-3, 6]))
dA = quad(lambda s: ms((2*s - 4)**2 + (s*s - 1)**2), [0, 1, 2, 3])
print(abs(float(dA) - 10.440) < 5e-4, float(dA) >= math.sqrt(45), abs(math.sqrt(45) - 6.708) < 5e-4)
# Example B
x2 = 1 + integrate(exp(t/2) - 2, (t, 0, 2))
y2 = 3 + quad(lambda s: msin(s*s), [0, 2])
print(simplify(x2 - (2*E - 5)) == 0, abs(float(x2) - 0.437) < 5e-4, abs(float(y2) - 3.805) < 5e-4)
v2 = (math.e - 2, math.sin(4))
print(abs(v2[0] - 0.718) < 5e-4, abs(v2[1] + 0.757) < 5e-4, abs(math.hypot(*v2) - 1.043) < 5e-4, v2[0] > 0 and v2[1] < 0)
dB = quad(lambda s: ms((me(0.5*s) - 2)**2 + msin(s*s)**2), [0, 2*math.log(2), math.sqrt(math.pi), 2])
disp = (float(x2) - 1, float(y2) - 3)
print(abs(float(dB) - 1.617) < 5e-4, abs(math.hypot(*disp) - 0.982) < 5e-4, math.hypot(*disp) <= float(dB))
# Example C
rC = Matrix([2*cos(pi*t), 2*sin(pi*t)])
print(rC.subs(t, 2) - rC.subs(t, 0) == zeros(2, 1), simplify(sqrt(sum(c**2 for c in rC.diff(t)))) == 2*pi, integrate(2*pi, (t, 0, 2)) == 4*pi)
# Practice
ra = Matrix([t**3 - 3*t**2, 2*t + 1]); va = ra.diff(t)
print(va.subs(t, 1) == Matrix([-3, 2]), sqrt(sum(c**2 for c in va.subs(t, 1))) == sqrt(13))           # a
print(solve(va[0] < 0, t).as_set() == Interval.open(0, 2))                                                          # b
vc = Matrix([6*t**2, 4 - 2*t]); dc = Matrix([integrate(c, (t, 1, 3)) for c in vc])
print(dc == Matrix([52, 0]), Matrix([2, 3]) + dc == Matrix([54, 3]))                                     # c
vd = Matrix([2*t, t**2 - 1])
print(expand(sum(c**2 for c in vd)) == expand((t**2 + 1)**2), integrate(t**2 + 1, (t, 0, 3)) == 12,
      Matrix([integrate(c, (t, 0, 3)) for c in vd]) == Matrix([9, 6]), abs(math.sqrt(117) - 10.817) < 5e-4)  # d
re_ = Matrix([t**2 - 6*t, t**3 - 27*t]); ve = re_.diff(t)
print(solve(ve[0], t) == [3], ve[1].subs(t, 3) == 0)                                                     # e
xf = integrate(1 + 2*cos(t), (t, 0, 4)); yf = integrate(sqrt(t), (t, 0, 4))
df = quad(lambda s: ms((1 + 2*mcos(s))**2 + s), [0, 4])
print(simplify(xf - (4 + 2*sin(4))) == 0, abs(float(xf) - 2.486) < 5e-4, yf == Rational(16, 3), abs(float(df) - 8.258) < 5e-4)  # f
print(math.hypot(4, 3) == 5, abs(math.degrees(math.atan2(3, 4)) - 36.87) < 5e-3)                         # g
