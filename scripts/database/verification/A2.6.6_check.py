"""A2.6.6 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, solve, Eq, S, Rational, E, log, exp, simplify, solveset, Reals, nsimplify
from math import log10, log as ln, e as E_
x = symbols('x', real=True)
res = []
def close(a, b, tol): return abs(a - b) <= tol
def realsols(eq):
    return set(simplify(s) for s in solve(eq, x) if s.is_real)
# Example A
res.append(("A(i) 8^(x-1)=32 -> 8/3", realsols(Eq(8**(x - 1), 32)) == {Rational(8, 3)}))
res.append(("A(ii) (1/9)^x = 27^(x+2) -> -6/5", realsols(Eq(Rational(1, 9)**x, 27**(x + 2))) == {Rational(-6, 5)}))
# Example B
s = realsols(Eq(4**(x + 1), 50))
res.append(("B(i) x = log50/log4 - 1 ≈ 1.8219", len(s) == 1 and close(float(list(s)[0]), 1.8219, 5e-5) and close(log10(50)/log10(4), 2.8219, 5e-5)))
s = realsols(Eq(25*10**(-0.3*x), 4))
res.append(("B(ii) x ≈ 2.6529", len(s) == 1 and close(float(list(s)[0]), 2.6529, 5e-5) and close(log10(0.16), -0.7959, 5e-5)))
# Example C
s = realsols(Eq(5*exp(2*x) - 3, 42))
res.append(("C x = ln 3 ≈ 1.0986", s == {log(3)} and close(ln(3), 1.0986, 5e-5)))
# Example D
s = realsols(Eq(exp(2*x) - 5*exp(x) + 6, 0))
res.append(("D(i) {ln2, ln3}", s == {log(2), log(3)} and close(ln(2), 0.6931, 5e-5)))
s = realsols(Eq(2**(2*x) - 2**x - 12, 0))
res.append(("D(ii) {2}", s == {2}))
# Practice
res.append(("4a {2}", realsols(Eq(3**(2*x), 81)) == {2}))
res.append(("4b {-3/5}", realsols(Eq(2**(x + 3), Rational(1, 16)**x)) == {Rational(-3, 5)}))
s = realsols(Eq(5**x, 72))
res.append(("4c ln72/ln5 ≈ 2.6572", len(s) == 1 and close(float(list(s)[0]), 2.6572, 5e-5) and close(ln(72), 4.2767, 5e-5) and close(ln(5), 1.6094, 5e-5)))
res.append(("4d {6}", realsols(Eq(3*2**(x - 1), 96)) == {6}))
s = realsols(Eq(12*10**(0.2*x), 60))
res.append(("4e 5 log 5 ≈ 3.4949", len(s) == 1 and close(float(list(s)[0]), 3.4949, 5e-5) and close(log10(5), 0.69897, 5e-6)))
s = realsols(Eq(exp(3*x) + 4, 20))
res.append(("4f ln16/3 ≈ 0.9242", len(s) == 1 and simplify(list(s)[0] - log(16)/3) == 0 and close(ln(16)/3, 0.9242, 5e-5) and close(ln(16), 2.7726, 5e-5)))
s = realsols(Eq(exp(2*x) - 7*exp(x) + 12, 0))
res.append(("4g {ln3, ln4}", s == {log(3), log(4)} and close(ln(4), 1.3863, 5e-5)))
t = symbols('t', real=True)
s = [v for v in solve(Eq(500*2**(t/3), 20000), t) if v.is_real]
res.append(("4h t ≈ 15.97 -> 16.0", len(s) == 1 and close(float(s[0]), 15.97, 0.005) and close(3*ln(40)/ln(2), 15.9658, 5e-5) and close(ln(40)/ln(2), 5.3219, 5e-5)))
# Brute-force numbers: 10^0.4, 10^0.5, 10^0.48
res.append(("KI 10^0.4≈2.51, 10^0.5≈3.16, 10^0.48≈3.02", close(10**0.4, 2.51, 0.005) and close(10**0.5, 3.16, 0.005) and close(10**0.48, 3.02, 0.005)))
# Methods and wording checked against Foerster-AT §6-8 (Examples 1–3), §6-10 Example 3; Stewart-PC §4.5 Guidelines and Example 5; Blakely-ACA §11.5 Properties 1–4.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
