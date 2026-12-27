from sympy import *
import math
th = symbols('theta', real=True)
def parts(r):
    x, y = r*cos(th), r*sin(th)
    return x, y, diff(x, th), diff(y, th)
def slope(r, a):
    x, y, dx, dy = parts(r)
    return simplify(dy.subs(th, a)/dx.subs(th, a))
# Example A
rA = 3*sin(2*th); x, y, dx, dy = parts(rA); a = pi/6
print(simplify(rA.subs(th, a) - 3*sqrt(3)/2) == 0, diff(rA, th).subs(th, a) == 3)
print(simplify(x.subs(th, a)) == Rational(9, 4), simplify(y.subs(th, a) - 3*sqrt(3)/4) == 0)
print(simplify(dy.subs(th, a)) == Rational(15, 4), simplify(dx.subs(th, a) - 3*sqrt(3)/4) == 0, simplify(slope(rA, a) - 5*sqrt(3)/3) == 0)
# graph line second point: x=1.25 -> y = 1.299 - 2.887
print(abs(float(y.subs(th, a)) - 1.299) < 1e-3, abs(float(y.subs(th, a) - slope(rA, a)) + 1.588) < 1e-3)
# Example B
rB = 4*cos(th); x, y, dx, dy = parts(rB)
hz = [s for s in solveset(dy, th, Interval.Ropen(0, pi))]
vt = [s for s in solveset(dx, th, Interval.Ropen(0, pi))]
print(sorted(hz) == [pi/4, 3*pi/4], all(dx.subs(th, s) != 0 for s in hz), sorted([(simplify(x.subs(th, s)), simplify(y.subs(th, s))) for s in hz]) == [(2, -2), (2, 2)])
print(sorted(vt) == [0, pi/2], all(dy.subs(th, s) != 0 for s in vt), sorted([(simplify(x.subs(th, s)), simplify(y.subs(th, s))) for s in vt]) == [(0, 0), (4, 0)])
X, Y = symbols('X Y'); print(simplify((x**2 + y**2 - 4*x)) == 0)
# Example C
rC1 = 3 - 2*cos(th); print(rC1.subs(th, pi/2) == 3, diff(rC1, th).subs(th, pi/2) == 2, slope(rC1, pi/2) == Rational(-2, 3))
rC2 = 1 + 2*cos(th); r0 = rC2.subs(th, 3*pi/4); d0 = diff(rC2, th).subs(th, 3*pi/4)
print(simplify(r0 - (1 - sqrt(2))) == 0, float(r0) < 0, simplify(d0 + sqrt(2)) == 0,
      abs(abs(1 + 2*math.cos(2.36)) - 0.420) < 5e-4, abs(abs(1 + 2*math.cos(2.40)) - 0.475) < 1e-3)
# Practice
ra = 2*th; x, y, dx, dy = parts(ra)
print((simplify(x.subs(th, pi/2)), simplify(y.subs(th, pi/2))) == (0, pi), slope(ra, pi/2) == -2/pi)              # a
rb = 2 + sin(th); x, y, dx, dy = parts(rb)
print((x.subs(th, 0), y.subs(th, 0)) == (2, 0), slope(rb, 0) == 2)                                              # b
rc = 1 + cos(th); x, y, dx, dy = parts(rc)
print(simplify(dy - (2*cos(th) - 1)*(cos(th) + 1)) == 0, simplify(dx + sin(th)*(1 + 2*cos(th))) == 0)
hz = [s for s in solveset(dy, th, Interval.Ropen(0, 2*pi)) if simplify(dx.subs(th, s)) != 0]
vt = [s for s in solveset(dx, th, Interval.Ropen(0, 2*pi)) if simplify(dy.subs(th, s)) != 0]
P = lambda s: (simplify(x.subs(th, s)), simplify(y.subs(th, s)))
print(sorted(hz) == [pi/3, 5*pi/3], set(P(s) for s in hz) == {(Rational(3, 4), 3*sqrt(3)/4), (Rational(3, 4), -3*sqrt(3)/4)})
print(sorted(vt) == [0, 2*pi/3, 4*pi/3], set(P(s) for s in vt) == {(2, 0), (Rational(-1, 4), sqrt(3)/4), (Rational(-1, 4), -sqrt(3)/4)},
      dx.subs(th, pi) == 0 and dy.subs(th, pi) == 0)                                                            # c
rd = 2*cos(3*th)
zs = sorted(solveset(rd, th, Interval.Ropen(0, pi)))
print(zs == [pi/6, pi/2, 5*pi/6], all(diff(rd, th).subs(th, s) != 0 for s in zs), [simplify(tan(s)) for s in [pi/6, 5*pi/6]] == [sqrt(3)/3, -sqrt(3)/3])  # d
re_ = 3 + 2*cos(2*th); print(re_.subs(th, pi/3) == 2, simplify(diff(re_, th).subs(th, pi/3) + 2*sqrt(3)) == 0)     # e
rf = 1 - 2*sin(th); print(simplify(rf.subs(th, 2*pi/3) - (1 - sqrt(3))) == 0, diff(rf, th).subs(th, 2*pi/3) == 1)   # f
f0, f1, a = 2, -1, pi/4
dyg = f1*sin(a) + f0*cos(a); dxg = f1*cos(a) - f0*sin(a)
print(simplify(dyg/dxg) == Rational(-1, 3))                                                                       # g
