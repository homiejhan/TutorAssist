"""PC.1.2 checks: average rates of change recomputed from each problem statement."""
from fractions import Fraction as F
import sympy as sp

x, t, r = sp.symbols('x t r')

def aroc(f, var, a, b):
    return sp.nsimplify((f.subs(var, b) - f.subs(var, a)) / (b - a))

out = []
# Example A: f = x^3 - 4x
f = x**3 - 4*x
out.append(("A f(-2)=0 f(1)=-3 f(3)=15", [f.subs(x, k) for k in (-2, 1, 3)] == [0, -3, 15]))
out.append(("A AROC[-2,1] = -1", aroc(f, x, -2, 1) == -1))
out.append(("A AROC[1,3] = 9", aroc(f, x, 1, 3) == 9))
# f increases on (-2, -2/sqrt3): derivative positive at -1.5
out.append(("A f increasing near x=-1.5 although AROC<0", sp.diff(f, x).subs(x, sp.Rational(-3, 2)) > 0))
out.append(("A turning point x=-2/sqrt(3) ~ -1.15", abs(float(-2/sp.sqrt(3)) + 1.1547) < 1e-3))

# Example B: hiker table
tb = [F(0), F(1, 2), F(3, 2), F(2), F(7, 2)]
eb = [5200, 5650, 6400, 6550, 6100]
r1 = (eb[2] - eb[0]) / (tb[2] - tb[0])
r2 = (eb[4] - eb[3]) / (tb[4] - tb[3])
out.append(("B AROC[0,1.5] = 800 ft/h", r1 == 800))
out.append(("B AROC[2,3.5] = -300 ft/h", r2 == -300))
out.append(("B AROC[0,3.5] = 900/3.5 = 257.14", abs(float((eb[4] - eb[0]) / (tb[4] - tb[0])) - 257.142857) < 1e-4))

# Example C: s = 4.9 t^2, rate at t = 2
s = sp.Rational(49, 10) * t**2
out.append(("C [2,2.1] = 20.09", aroc(s, t, 2, sp.Rational(21, 10)) == sp.Rational(2009, 100)))
out.append(("C [1.9,2] = 19.11", aroc(s, t, sp.Rational(19, 10), 2) == sp.Rational(1911, 100)))
out.append(("C [2,2.01] = 19.649", aroc(s, t, 2, sp.Rational(201, 100)) == sp.Rational(19649, 1000)))
out.append(("C [1.99,2] = 19.551", aroc(s, t, sp.Rational(199, 100), 2) == sp.Rational(19551, 1000)))
out.append(("C [1.9,2.1] = 19.6", aroc(s, t, sp.Rational(19, 10), sp.Rational(21, 10)) == sp.Rational(196, 10)))
out.append(("C s(2) = 19.6, s(2.1)=21.609, s(1.9)=17.689",
            s.subs(t, 2) == sp.Rational(196, 10) and s.subs(t, sp.Rational(21, 10)) == sp.Rational(21609, 1000)
            and s.subs(t, sp.Rational(19, 10)) == sp.Rational(17689, 1000)))

# Practice
fa = 2*x**2 - 5*x + 1
out.append(("(a) f(1)=-2, f(4)=13, AROC 5", fa.subs(x, 1) == -2 and fa.subs(x, 4) == 13 and aroc(fa, x, 1, 4) == 5))
gb = 12 / x
out.append(("(b) g(2)=6, g(6)=2, AROC -1", gb.subs(x, 2) == 6 and gb.subs(x, 6) == 2 and aroc(gb, x, 2, 6) == -1))
tc = [0, 20, 45, 60, 90]; bc = [100, 88, 70, 64, 40]
c1 = F(bc[2] - bc[0], tc[2] - tc[0]); c2 = F(bc[4] - bc[3], tc[4] - tc[3])
out.append(("(c) [0,45] = -2/3 %/min, [60,90] = -4/5 %/min, second faster", c1 == F(-2, 3) and c2 == F(-4, 5) and abs(c2) > abs(c1)))
h = x**3
out.append(("(d) [0,2] = 4, [-1,1] = 1", aroc(h, x, 0, 2) == 4 and aroc(h, x, -1, 1) == 1))
A = sp.pi * r**2
ae = sp.simplify((A.subs(r, sp.Rational(51, 10)) - A.subs(r, sp.Rational(49, 10))) / sp.Rational(2, 10))
out.append(("(e) [4.9,5.1] = 10 pi ~ 31.4", sp.simplify(ae - 10*sp.pi) == 0 and abs(float(ae) - 31.4159) < 1e-3))
out.append(("(e) A(5.1)=26.01pi, A(4.9)=24.01pi", A.subs(r, sp.Rational(51, 10)) == sp.Rational(2601, 100)*sp.pi and A.subs(r, sp.Rational(49, 10)) == sp.Rational(2401, 100)*sp.pi))
q = x**2
out.append(("(f) x^2 on [-3,3]: AROC 0 but not constant", aroc(q, x, -3, 3) == 0 and q.subs(x, 0) != q.subs(x, 3)))
R = -sp.Rational(1, 2)*x**2 + 40*x
out.append(("(g) R(10)=350 R(20)=600 AROC 25", R.subs(x, 10) == 350 and R.subs(x, 20) == 600 and aroc(R, x, 10, 20) == 25))
out.append(("(g) R(40)=800 R(50)=750 AROC -5", R.subs(x, 40) == 800 and R.subs(x, 50) == 750 and aroc(R, x, 40, 50) == -5))
dh = [10, 12, 14, 16]; hh = [F(82, 10), F(96, 10), F(114, 10), F(130, 10)]
out.append(("(h) estimate at day 14 via [12,16] = 0.85", (hh[3] - hh[1]) / (dh[3] - dh[1]) == F(85, 100)))
out.append(("(h) one-sided [12,14]=0.9, [14,16]=0.8", (hh[2]-hh[1])/2 == F(9, 10) and (hh[3]-hh[2])/2 == F(8, 10)))

for name, ok in out:
    print(ok, name)
