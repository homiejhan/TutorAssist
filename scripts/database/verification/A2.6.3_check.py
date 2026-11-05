"""A2.6.3 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import log, S, Rational, E, exp, N, sqrt, root, symbols, solve, Eq, simplify
from math import log10, log as ln, e
res = []
def lg(x, b): return simplify(log(S(x), S(b)))  # exact when possible
def close(a, b, tol): return abs(a - b) <= tol
# Example A
res.append(("A 2^5=32 <-> log_2 32 = 5", 2**5 == 32 and lg(32, 2) == 5))
res.append(("A 10^-2=0.01 <-> log 0.01=-2", S(10)**-2 == Rational(1, 100) and lg(Rational(1, 100), 10) == -2))
res.append(("A (1/2)^-3 = 8", Rational(1, 2)**-3 == 8))
res.append(("A e^1.4 ≈ 4.055", close(e**1.4, 4.055, 5e-4)))
res.append(("A 7^0=1", 7**0 == 1))
# Example B
res.append(("B log_4 64 = 3", lg(64, 4) == 3))
res.append(("B log_3 (1/81) = -4", lg(Rational(1, 81), 3) == -4))
res.append(("B log_25 5 = 1/2", lg(5, 25) == Rational(1, 2)))
res.append(("B log 1000 = 3", lg(1000, 10) == 3))
res.append(("B ln e^2 = 2", log(E**2) == 2))
# Example C
res.append(("C(i) 5^-2 = 1/25", S(5)**-2 == Rational(1, 25) and lg(Rational(1, 25), 5) == -2))
res.append(("C(ii) 8^(4/3)=16 and 16^(3/4)=8", S(8)**Rational(4, 3) == 16 and S(16)**Rational(3, 4) == 8))
res.append(("C(iii) 16^(-1/4)=1/2 and (1/2)^-4=16", S(16)**Rational(-1, 4) == Rational(1, 2) and Rational(1, 2)**-4 == 16))
# Example D
res.append(("D log 275 ≈ 2.439; ln 20 ≈ 2.996", close(log10(275), 2.439, 5e-4) and close(ln(20), 2.996, 5e-4)))
res.append(("D e^3 ≈ 20.09", close(e**3, 20.09, 0.005)))
res.append(("D 10^1.6 ≈ 39.81; e^-0.5 ≈ 0.607", close(10**1.6, 39.81, 0.005) and close(e**-0.5, 0.607, 5e-4)))
res.append(("D checks 10^2.439≈274.8, log 39.81 ≈1.600, ln .607≈-0.499", close(10**2.439, 274.8, 0.1) and close(log10(39.81), 1.600, 5e-4) and close(ln(0.607), -0.499, 5e-4)))
# CM
res.append(("CM ln 100 ≈ 4.605", close(ln(100), 4.605, 5e-4)))
# Practice
res.append(("4a", 3**4 == 81 and S(10)**-3 == Rational(1, 1000) and E**0 == 1 and Rational(1, 4)**-2 == 16))
res.append(("4b", S(2)**-3 == Rational(1, 8) and 10**5 == 100000 and close(e**1.946, 7, 0.005) and S(9)**Rational(1, 2) == 3))
res.append(("4c", lg(125, 5) == 3 and lg(Rational(1, 32), 2) == -5 and lg(2, 16) == Rational(1, 4) and lg(Rational(1, 10), 10) == -1 and log(E**5) == 5 and lg(7, 7) == 1))
res.append(("4d", 3**4 == 81 and S(2)**-5 == Rational(1, 32) and S(10)**-2 == Rational(1, 100) and E**1 == E))
res.append(("4e b=5, 1/2, 4, 27", 5**3 == 125 and Rational(1, 2)**-2 == 4 and S(4)**Rational(5, 2) == 32 and S(27)**Rational(2, 3) == 9))
res.append(("4e uniqueness via reciprocal powers", S(125)**Rational(1, 3) == 5 and S(4)**Rational(-1, 2) == Rational(1, 2) and S(32)**Rational(2, 5) == 4 and S(9)**Rational(3, 2) == 27))
res.append(("4f ln 0.3, log 8500", close(ln(0.3), -1.204, 5e-4) and close(log10(8500), 3.929, 5e-4)))
res.append(("4f 10^3.2, e^2.5", close(10**3.2, 1584.89, 0.005) and close(e**2.5, 12.18, 0.005)))
y = symbols('y', real=True)
res.append(("4g 5^y=0, 2^y=-16, 1^y=7 have no real y", solve(Eq(S(5)**y, 0), y) == [] and solve(Eq(S(2)**y, -16), y) == [] and solve(Eq(S(1)**y, 7), y) == []
            and all(5**k > 0 and 2**k > 0 for k in [-10, -1, -0.5, 0, 0.5, 1, 10])))
res.append(("4h M=6.3; 10^1.7≈50.1; log 50.1≈1.70", close(log10(10**6.3), 6.3, 1e-9) and close(10**1.7, 50.1, 0.05) and close(log10(50.1), 1.70, 0.005)))
# Definition y = log_b x iff b^y = x (x>0, b>0, b≠1), names logarithm/base/argument: Foerster-AT §6-9 p. 269–270; log 10^x = x: Foerster §6-8 p. 265; Basic Properties, common/natural log: Blakely-ACA §11.2.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
