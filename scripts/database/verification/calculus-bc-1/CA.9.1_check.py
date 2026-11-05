from sympy import *
t = symbols('t', real=True)
X = symbols('X', real=True)
def slope(x, y): return simplify(diff(y, t)/diff(x, t))
def second(x, y): return simplify(diff(slope(x, y), t)/diff(x, t))
# Example A
xA, yA = t**2 - 3, t**3 - 2*t
print((xA.subs(t, 2), yA.subs(t, 2)) == (1, 4), slope(xA, yA).subs(t, 2) == Rational(5, 2))
yel = (X + 3)**Rational(3, 2) - 2*(X + 3)**Rational(1, 2)
print(simplify(diff(yel, X).subs(X, 1)) == Rational(5, 2))
# Example B
xB, yB = 2*cos(t), sin(2*t)
hz = solve(Eq(diff(yB, t), 0), t)
hz = sorted(set([nsimplify(s % (2*pi)) for s in [pi/4, 3*pi/4, 5*pi/4, 7*pi/4]]))
ok = all(simplify(diff(yB, t).subs(t, s)) == 0 and simplify(diff(xB, t).subs(t, s)) != 0 for s in hz)
pts = [(simplify(xB.subs(t, s)), simplify(yB.subs(t, s))) for s in hz]
print(ok, pts == [(sqrt(2), 1), (-sqrt(2), -1), (-sqrt(2), 1), (sqrt(2), -1)])
vt = [0, pi]
print(all(diff(xB, t).subs(t, s) == 0 and diff(yB, t).subs(t, s) != 0 for s in vt), [(xB.subs(t, s), yB.subs(t, s)) for s in vt] == [(2, 0), (-2, 0)])
print(slope(xB, yB).subs(t, pi/2) == 1, slope(xB, yB).subs(t, 3*pi/2) == -1, xB.subs(t, pi/2) == 0, yB.subs(t, 3*pi/2) == 0)
# all solutions of dy/dt = 0 in [0, 2pi) are those four
print(len([s for s in solveset(diff(yB, t), t, Interval.Ropen(0, 2*pi))]) == 4)
# Example C
print(simplify(second(xA, yA) - (3*t**2 + 2)/(4*t**3)) == 0, second(xA, yA).subs(t, 2) == Rational(7, 16),
      (diff(yA, t, 2)/diff(xA, t, 2)).subs(t, 2) == 6, simplify(diff(yel, X, 2).subs(X, 1)) == Rational(7, 16))
# Practice
xa, ya = 3*t - 1, t**2 + 2
print((xa.subs(t, 3), ya.subs(t, 3)) == (8, 11), slope(xa, ya).subs(t, 3) == 2)                     # a
xb, yb = sin(t), cos(2*t)
print((xb.subs(t, pi/6), simplify(yb.subs(t, pi/6))) == (Rational(1, 2), Rational(1, 2)), simplify(slope(xb, yb).subs(t, pi/6)) == -2,
      simplify(yb - (1 - 2*xb**2)) == 0)                                                               # b
xc, yc = t**3 - 3*t, t**2 - 4
print(solve(diff(yc, t), t) == [0], diff(xc, t).subs(t, 0) != 0, (xc.subs(t, 0), yc.subs(t, 0)) == (0, -4),
      sorted(solve(diff(xc, t), t)) == [-1, 1], (xc.subs(t, 1), yc.subs(t, 1)) == (-2, -3), (xc.subs(t, -1), yc.subs(t, -1)) == (2, -3))  # c
tp = symbols('tp', positive=True)
print(simplify(second(t**2, log(t)).subs(t, tp) + 1/(2*tp**4)) == 0)                                    # d
print(simplify(second(2*cos(t), 3*sin(t)).subs(t, pi/4) + 3*sqrt(2)/2) == 0, abs(float(-3*sqrt(2)/2) + 2.121) < 1e-3)   # e
m = Rational(6, -3); print(m == -2, 4 + m*(Rational(7, 10) - 1) == Rational(46, 10))                     # f
print(limit(slope(t**2, t**3), t, 0) == 0)                                                               # g
