import math
import numpy as np
import sympy as sp
from scipy.optimize import curve_fit

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

t = sp.symbols('t', real=True)
a_, b_, c_ = sp.symbols('a b c', positive=True)
F = c_ / (1 + a_ * sp.exp(-b_ * t))
# Key ideas: limit, f(0), inflection at t = ln a / b with value c/2 (second derivative zero)
chk("limit t->oo = c", sp.limit(F, t, sp.oo) == c_)
chk("limit t->-oo = 0", sp.limit(F, t, -sp.oo) == 0)
chk("f(0)=c/(1+a)", sp.simplify(F.subs(t, 0) - c_ / (1 + a_)) == 0)
f2 = sp.diff(F, t, 2)
tin = sp.log(a_) / b_
chk("f''(ln a / b) = 0", sp.simplify(f2.subs(t, tin)) == 0)
chk("f(ln a / b) = c/2", sp.simplify(F.subs(t, tin) - c_ / 2) == 0)
num = dict(a=39, b=0.6, c=1200)
f2n = sp.lambdify(t, f2.subs({a_: 39, b_: sp.Rational(3, 5), c_: 1200}))
chk("concave up before, down after", f2n(3) > 0 and f2n(9) < 0)
chk("early approx: F / ((c/a)e^{bt}) = 1/(1 + e^{bt}/a) -> 1 when e^{bt} << a", sp.simplify(F / (c_ / a_ * sp.exp(b_ * t)) - 1 / (1 + sp.exp(b_ * t) / a_)) == 0 and abs(1200 / (1 + 39 * math.exp(0)) / (1200 / 39) - 39 / 40) < 1e-12)

L = lambda tt, c, a, b: c / (1 + a * np.exp(-b * tt))
def when(y0, c, a, b):
    return -1 / b * math.log((c / y0 - 1) / a)

# Example A
chk("A P(0)=30", L(0, 1200, 39, 0.6) == 30)
chk("A inflection 6.11", round(math.log(39) / 0.6, 2) == 6.11)
tA = when(1000, 1200, 39, 0.6)
chk("A P=1000 at 8.79", round(tA, 2) == 8.79 and round(math.log(195) / 0.6, 2) == 8.79)
chk("A check", round(1 + 39 * math.exp(-5.274), 3) == 1.200 and round(L(8.79, 1200, 39, 0.6)) == 1000)
chk("A graph window", 30 * math.exp(0.6 * 14) > 1400 and 1200 < 1400)
# Example B
aB = (5000 - 200) / 200
bB = -math.log((5000 / 800 - 1) / aB) / 3
chk("B a=24", aB == 24)
chk("B 0.21875", math.isclose((5000 / 800 - 1) / 24, 0.21875))
chk("B b=0.5066", round(bB, 4) == 0.5066)
chk("B fastest 6.27", round(math.log(24) / bB, 2) == 6.27)
chk("B check N(3)=800", round(L(3, 5000, 24, bB), 6) == 800 and round(3 * bB, 4) == 1.5198)

# Example C regression (independent nonlinear least squares)
tC = np.arange(0, 13, 2.0); yC = np.array([2.1, 5.0, 11.8, 22.5, 33.0, 39.6, 42.8])
(c, a, b), _ = curve_fit(L, tC, yC, p0=(45, 20, 0.5), maxfev=20000)
chk("C c=44.7 a=21.8 b=0.515", round(c, 1) == 44.7 and round(a, 1) == 21.8 and round(b, 3) == 0.515)
chk("C inflection 5.98 at 22.3", round(math.log(a) / b, 2) == 5.98 and round(c / 2, 1) == 22.3)
chk("C ln21.77/0.5148", round(math.log(21.77) / 0.5148, 2) == 5.98)
chk("C y(14)=44.0", round(L(14, c, a, b), 1) == 44.0)
chk("C y(8)=33.0 y(12)=42.75", round(L(8, c, a, b), 1) == 33.0 and round(L(12, c, a, b), 2) == 42.75)

# Practice
chk("(a) 800, 50, 264", L(0, 800, 15, 0.4) == 50 and round(L(5, 800, 15, 0.4)) == 264 and round(1 + 15 * math.exp(-2), 3) == 3.030)
chk("(b) (6.77, 400)", round(math.log(15) / 0.4, 2) == 6.77)
chk("(c) 9.52", round(when(600, 800, 15, 0.4), 2) == 9.52 and round(math.log(45) / 0.4, 2) == 9.52)
aD = (2000 - 50) / 50; bD = -math.log((2000 / 400 - 1) / aD) / 4
chk("(d) a=39 b=0.5693", aD == 39 and round(bD, 4) == 0.5693)
chk("(d) check P(4)=400", round(L(4, 2000, 39, bD), 6) == 400)
chk("(e) N(0)=5, t=6.33, 750", L(0, 1500, 299, 0.9) == 5 and round(math.log(299) / 0.9, 2) == 6.33)
chk("(f) inflection 4.16, 45", round(math.log(8) / 0.5, 2) == 4.16 and math.isclose(L(math.log(8) / 0.5, 90, 8, 0.5), 45))
chk("(f) g<90 on grid", all(L(tt, 90, 8, 0.5) < 90 for tt in np.linspace(-20, 60, 400)))
tg = np.arange(0, 9.0); yg = np.array([12, 21, 38, 62, 95, 124, 146, 160, 167.0])
(c, a, b), _ = curve_fit(L, tg, yg, p0=(170, 13, 0.7), maxfev=20000)
chk("(g) c=176 a=15.3 b=0.720", round(c) == 176 and round(a, 1) == 15.3 and round(b, 3) == 0.720)
chk("(g) inflection 3.79, y~88", round(math.log(a) / b, 2) == 3.79 and round(c / 2) == 88 and round(math.log(15.34) / 0.7204, 2) == 3.79)
chk("(g) y(10)=174", round(L(10, c, a, b)) == 174)
chk("(g) y(4)=94.4 y(8)=167.5", round(L(4, c, a, b), 1) == 94.4 and round(L(8, c, a, b), 1) == 167.5)
A = (10000 - 400) / 400
chk("(h) A=24, n(10)=4556", A == 24 and round(L(10, 10000, A, 0.3)) == 4556 and round(1 + 24 * math.exp(-3), 3) == 2.195)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
