from sympy import *
from mpmath import quad, cos as mcos, exp as mexp, log as mlog
t = symbols('t', real=True)
def integ(v, c): return Matrix([integrate(comp, t) for comp in v]) + Matrix(c)
def fit(v, t0, r0):
    R = Matrix([integrate(comp, t) for comp in v])
    return R + (Matrix(r0) - R.subs(t, t0))
# Example A
rA = fit([3*t**2 - 2, exp(t)], 0, [1, -2])
print(simplify(rA - Matrix([t**3 - 2*t + 1, exp(t) - 3])) == zeros(2, 1), rA.subs(t, 2) == Matrix([5, exp(2) - 3]), abs(float(exp(2) - 3) - 4.389) < 1e-3)
# Example B
vB = fit([0, -Rational(49, 5)], 0, [15, 20])
rB = fit(list(vB), 0, [0, 2])
print(vB == Matrix([15, 20 - Rational(49, 5)*t]), simplify(rB - Matrix([15*t, 2 + 20*t - Rational(49, 10)*t**2])) == zeros(2, 1))
roots = [r for r in solve(rB[1], t) if r > 0]
print(len(roots) == 1, abs(float(roots[0]) - 4.179) < 1e-3, abs(float(15*roots[0]) - 62.689) < 1e-3,
      simplify(roots[0] - (20 + sqrt(Rational(4392, 10)))/Rational(98, 10)) == 0)
# Example C
xC = 3 + quad(lambda s: mcos(s*s), [1, 3]); yC = 5 + quad(lambda s: mexp(0.5*s), [1, 3])
print(abs(float(xC) - 2.798) < 5e-4, abs(float(quad(lambda s: mcos(s*s), [1, 3])) + 0.20166) < 5e-5, abs(float(yC) - 10.666) < 5e-4,
      abs(float(5 + 2*(exp(Rational(3, 2)) - exp(Rational(1, 2)))) - float(yC)) < 1e-9)
print(abs(float(sqrt(pi/2)) - 1.2533) < 1e-4, abs(float(sqrt(3*pi/2)) - 2.1708) < 1e-4)
# Practice
print(simplify(integ([4*t**3 - 1, 2*cos(2*t)], [0, 0]) - Matrix([t**4 - t, sin(2*t)])) == zeros(2, 1))                   # a
print(Matrix([integrate(sqrt(t), (t, 1, 4)), integrate(1/t, (t, 1, 4))]) == Matrix([Rational(14, 3), log(4)]))          # b
rc = fit([2*t + 1, 3*t**2], 0, [-1, 4]); print(rc == Matrix([t**2 + t - 1, t**3 + 4]), rc.subs(t, 2) == Matrix([5, 12]))  # c
rd = fit([sin(pi*t), 1/(t + 1)], 0, [2, 0]); print(simplify(rd.subs(t, 1) - Matrix([2 + 2/pi, log(2)])) == zeros(2, 1), abs(float(2 + 2/pi) - 2.637) < 1e-3)  # d
ve = fit([6*t, -2], 0, [1, 4]); re_ = fit(list(ve), 0, [0, 0])
print(ve == Matrix([3*t**2 + 1, 4 - 2*t]), re_ == Matrix([t**3 + t, 4*t - t**2]), re_.subs(t, 2) == Matrix([10, 4]))   # e
xf = 1 + quad(lambda s: mlog(1 + s*s), [0, 2]); yf = -1 + quad(lambda s: mexp(-s*s), [0, 2])
print(abs(float(xf) - 2.433) < 5e-4, abs(float(yf) + 0.118) < 5e-4)                                                     # f
vg = fit([0, -32], 0, [40, 48]); rg = fit(list(vg), 0, [0, 0])
tm = solve(diff(rg[1], t), t)[0]; tl = [r for r in solve(rg[1], t) if r > 0][0]
print(rg == Matrix([40*t, 48*t - 16*t**2]), tm == Rational(3, 2), rg[1].subs(t, tm) == 36, tl == 3, rg[0].subs(t, tl) == 120)  # g
