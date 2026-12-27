from sympy import *
import math
x, b = symbols('x b', positive=True)
n = symbols('n', integer=True, positive=True)
R = Rational
out = []
def dec_from(f, N):
    """f'(x) < 0 for all x >= N: check sign numerically on a grid and symbolically where possible."""
    fp = diff(f, x)
    pts = [N + 0.01*k for k in range(0, 20000)]
    return all(fp.subs(x, p).evalf() < 0 for p in pts[::50])
# Example A
fA = x/(x**2 + 1)**2
out.append(("A f' formula", simplify(diff(fA, x) - (1 - 3*x**2)/(x**2 + 1)**3) == 0))
out.append(("A decreasing x>=1", dec_from(fA, 1)))
out.append(("A integral 1/4", integrate(fA, (x, 1, oo)) == R(1, 4)))
s50 = sum(k/(k*k + 1)**2 for k in range(1, 51))
print("  s50 =", s50, " S ~", sum(k/(k*k + 1)**2 for k in range(1, 10**6)))
out.append(("A s50 ~ 0.3969 within [1/4,1/2]", abs(s50 - 0.3969) < 5e-5 and 0.25 <= s50 <= 0.5))
# Example B
fB = x/(x**2 + 3)
out.append(("B f'", simplify(diff(fB, x) - (3 - x**2)/(x**2 + 3)**2) == 0))
out.append(("B decreasing x>=2", dec_from(fB, 2)))
out.append(("B increasing at x=1", diff(fB, x).subs(x, 1) > 0))
out.append(("B integral diverges", integrate(fB, (x, 2, oo)) == oo))
out.append(("B terms", [R(k, k*k + 3) for k in (1, 2, 3)] == [R(1, 4), R(2, 7), R(1, 4)]))
# Example C
fC = x*exp(-x)
out.append(("C f'", simplify(diff(fC, x) - exp(-x)*(1 - x)) == 0))
out.append(("C integral 2/e", simplify(integrate(fC, (x, 1, oo)) - 2/E) == 0))
out.append(("C antiderivative", simplify(diff(-x*exp(-x) - exp(-x), x) - fC) == 0))
s20 = sum(k*math.exp(-k) for k in range(1, 21))
S = math.e/(math.e - 1)**2
print("  s20 =", s20, " exact S =", S)
out.append(("C s20 ~ 0.9207", abs(s20 - 0.9207) < 5e-5))
out.append(("C 2/e ~ .7358, 3/e ~ 1.104, bound", abs(2/math.e - 0.7358) < 5e-5 and abs(3/math.e - 1.104) < 5e-4 and 2/math.e <= S <= 3/math.e))
out.append(("C decreasing on [1,oo)", dec_from(fC, 1.001) and diff(fC, x).subs(x, 1) == 0))
# Example D
fD = 1/(x*log(x)**2)
out.append(("D integral 1/ln2", simplify(integrate(fD, (x, 2, oo)) - 1/log(2)) == 0))
out.append(("D antiderivative", simplify(diff(-1/log(x), x) - fD) == 0))
out.append(("D decreasing x>=2", dec_from(fD, 2)))
# Practice
fa = 1/(3*x + 2)
out.append(("(a) diverges", integrate(fa, (x, 1, oo)) == oo))
fb = 1/(x**2 + 9)
Ib = integrate(fb, (x, 1, oo))
out.append(("(b) value", abs(float(Ib) - float(R(1, 3)*(pi/2 - atan(R(1, 3))))) < 1e-12 and abs(float(Ib) - 0.416) < 5e-4))
fc = x**2*exp(-x**3)
out.append(("(c) f'", simplify(diff(fc, x) - exp(-x**3)*(2*x - 3*x**4)) == 0))
out.append(("(c) decreasing x>=1", dec_from(fc, 1)))
out.append(("(c) integral", simplify(integrate(fc, (x, 1, oo)) - 1/(3*E)) == 0))
fd = 1/(x*sqrt(log(x)))
out.append(("(d) antiderivative", simplify(diff(2*sqrt(log(x)), x) - fd) == 0))
out.append(("(d) diverges", limit(2*sqrt(log(b)), b, oo) == oo))
fe = log(x)/x**2
out.append(("(e) f'", simplify(diff(fe, x) - (1 - 2*log(x))/x**3) == 0))
out.append(("(e) sqrt(e) ~1.65", abs(math.sqrt(math.e) - 1.65) < 0.005))
out.append(("(e) decreasing x>=2", dec_from(fe, 2)))
out.append(("(e) integral 1", integrate(fe, (x, 1, oo)) == 1))
ff = 1/(x**2 + x)
out.append(("(f) integral ln2", simplify(integrate(ff, (x, 1, oo)) - log(2)) == 0))
out.append(("(f) sum 1", summation(1/(n**2 + n), (n, 1, oo)) == 1))
out.append(("(f) ln2 ~ .693", abs(math.log(2) - 0.693) < 5e-4))
# (g)
g = lambda t: (1 + math.cos(t))/t**2
out.append(("(g) f(pi)=0, f(2pi)>0", abs(g(math.pi)) < 1e-12 and g(2*math.pi) > 0))
out.append(("(g) rises again after every zero", all(g((2*k+1)*math.pi) < 1e-12 and g((2*k+2)*math.pi) > 0 for k in range(50))))
out.append(("(g) a_n <= 2/n^2 and > 0", all(0 < g(k) <= 2/k**2 for k in range(1, 10000))))
# (h)
Fh = 4 - 4/sqrt(b)
out.append(("(h) integral 4", limit(Fh, b, oo) == 4))
fh = diff(4 - 4/sqrt(x), x)
out.append(("(h) f = 2x^-3/2", simplify(fh - 2*x**R(-3, 2)) == 0 and fh.subs(x, 1) == 2))
Sh = float(2*zeta(R(3, 2)))
print("  (h) sum =", Sh)
out.append(("(h) 4<=S<=6 and ~5.22", 4 <= Sh <= 6 and abs(Sh - 5.22) < 0.005))
for name, ok in out:
    print(name, ok)
