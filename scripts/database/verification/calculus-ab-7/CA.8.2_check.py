from sympy import *
t, u = symbols('t u', real=True)
def dist(v, a, b):
    # total distance via numeric integral of |v| and via splitting at sign changes
    zs = sorted([z for z in solve(Eq(v, 0), t) if z.is_real and a < z < b])
    pts = [a] + zs + [b]
    return sum(abs(integrate(v, (t, pts[i], pts[i+1]))) for i in range(len(pts)-1))
import scipy.integrate as si
def numdist(v, a, b):
    f = lambdify(t, Abs(v), 'math'); return si.quad(f, float(a), float(b), limit=200)[0]
# Example A
v = t**2 - 4*t + 3
print(integrate(v, (t, 0, 4)) == Rational(4, 3), 2 + integrate(v, (t, 0, 4)) == Rational(10, 3))
print(dist(v, 0, 4) == 4, abs(numdist(v, 0, 4) - 4) < 1e-9)
# Example B
vB = -4 + integrate(6*u - 2, (u, 0, t))
print(simplify(vB - (3*t**2 - 2*t - 4)) == 0, 1 + integrate(vB, (t, 0, 3)) == 7)
# Example C (piecewise graph)
x = t
vC = Piecewise((2*t, t <= 2), (4, t <= 4), (12 - 2*t, t <= 6), (6 - t, True))
print(5 + integrate(vC, (t, 0, 8)) == 19, integrate(Abs(vC), (t, 0, 8)) == 18, 5 + integrate(vC, (t, 0, 6)) == 21)
# Practice
va = 3*t**2 - 6*t
print(integrate(va, (t, 0, 3)) == 0, dist(va, 0, 3) == 8)                       # a
vb = 6 - 2*t; sb = -3 + integrate(vb.subs(t, u), (u, 0, t))
print(simplify(sb - (-3 + 6*t - t**2)) == 0, sb.subs(t, 5) == 2, dist(vb, 0, 5) == 13)  # b
vc = 5 + integrate(4 - 6*u, (u, 0, t))
print(vc.subs(t, 2) == 1, integrate(vc, (t, 0, 2)) == 10)                         # c
vd = sin(pi*t/2)
print(simplify(integrate(vd, (t, 0, 3)) - 2/pi) == 0,
      simplify(integrate(vd, (t, 0, 2)) - integrate(vd, (t, 2, 3)) - 6/pi) == 0,
      abs(numdist(vd, 0, 3) - 6/pi.evalf()) < 1e-9)                               # d
ve = Piecewise((2*t - 2, t <= 3), (4, t <= 5), (24 - 4*t, True))
s = lambda T: -2 + integrate(ve, (t, 0, T))
cands = {T: s(T) for T in [0, 1, 6, 7]}
print(s(7) == 9, integrate(Abs(ve), (t, 0, 7)) == 17, max(cands, key=cands.get) == 6 and cands[6] == 11)  # e
vf = 4 + integrate(Rational(6, 10)*u, (u, 0, t))
print(vf.subs(t, 10) == 34, integrate(vf, (t, 0, 10)) == 140)                     # f
vg = 64 - 32*t; sg = 80 + integrate(vg, (t, 0, t))
land = [r for r in solve(sg, t) if r > 0]
print(land == [5], dist(vg, 0, 5) == 208, sg.subs(t, 5) - 80 == -80)               # g
ts = [0, 2, 4, 6, 8]; vs = [3, 5, 2, -1, -4]
tr = sum(Rational(ts[i+1]-ts[i], 2)*(vs[i]+vs[i+1]) for i in range(4))
print(tr == 11, 10 + tr == 21)                                                    # h (interpretation checked against Demana §8.1 Ex. 3)
