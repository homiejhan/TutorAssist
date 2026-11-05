"""A2.6.5 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, log, S, Rational, E, simplify, sqrt, expand_log, logcombine, cbrt
from math import log10, log as ln
res = []
def close(a, b, tol): return abs(a - b) <= tol
x, y, z, b, I, I0 = symbols('x y z b I I0', positive=True)
# Example A
res.append(("A log 72 ≈ 1.857 (3*0.301+2*0.477)", close(3*0.301 + 2*0.477, 1.857, 1e-9) and close(log10(72), 1.8573, 5e-5)))
res.append(("A log(2/5) ≈ -0.398", close(0.301 - 0.699, -0.398, 1e-9) and close(log10(0.4), -0.3979, 5e-5)))
res.append(("A log sqrt5 ≈ 0.3495", close(0.5*0.699, 0.3495, 1e-9) and close(log10(5**0.5), 0.3495, 5e-5)))
# Example B
lhs = log(x**2*sqrt(y)/z**3, b); rhs = 2*log(x, b) + Rational(1, 2)*log(y, b) - 3*log(z, b)
res.append(("B(i) expansion", simplify(expand_log(lhs, force=True) - rhs) == 0))
lhs = log((x + 1)**4/(E*x)); rhs = 4*log(x + 1) - 1 - log(x)
res.append(("B(ii) expansion", simplify(expand_log(lhs, force=True) - rhs) == 0))
res.append(("B check x=10,y=100,z=10 -> 0", close(log10(100*10/1000), 0, 1e-12)))
# Example C
res.append(("C(i) = log 50", simplify(logcombine(2*log(5) + 3*log(2) - log(4), force=True) - log(50)) == 0))
res.append(("C(i) numeric 1.699", close(2*0.699 + 3*0.301 - 0.602, 1.699, 1e-9) and close(log10(50), 1.699, 5e-4)))
res.append(("C(ii) = ln(3 sqrt x / y^2)", simplify(Rational(1, 2)*log(x) - 2*log(y) + log(3) - log(3*sqrt(x)/y**2)) == 0))
# Example D
res.append(("D log_5 80 ≈ 2.7227", close(ln(80)/ln(5), 2.7227, 5e-5) and close(ln(80), 4.3820, 5e-5) and close(ln(5), 1.6094, 5e-5)))
res.append(("D log_{1/3} 20 ≈ -2.7268", close(ln(20)/ln(1/3), -2.7268, 5e-5) and close(ln(20), 2.9957, 5e-5) and close(ln(1/3), -1.0986, 5e-5)))
res.append(("D checks 5^2.7227≈80, 3^2.7268≈20", close(5**2.7227, 80, 0.01) and close(3**2.7268, 20, 0.01)))
# Gold box numeric
res.append(("gold log(2+8)=1, log2+log8≈1.204", log10(10) == 1 and close(log10(2) + log10(8), 1.204, 5e-4)))
res.append(("CM (log 100)^3=8, log(100^3)=6", log10(100)**3 == 8 and close(log10(100**3), 6, 1e-12)))
# Practice
res.append(("4a log 18 ≈ 1.255", close(0.301 + 2*0.477, 1.255, 1e-9) and close(log10(18), 1.2553, 5e-5)))
res.append(("4a log 1.5 ≈ 0.176", close(0.477 - 0.301, 0.176, 1e-9) and close(log10(1.5), 0.1761, 5e-5)))
res.append(("4a log cbrt2 ≈ 0.100", close(0.301/3, 0.1003, 5e-4) and close(log10(2**(1/3)), 0.1003, 5e-5)))
res.append(("4b", simplify(expand_log(log(16*x**3/y, 4), force=True) - (2 + 3*log(x, 4) - log(y, 4))) == 0))
res.append(("4c", simplify(expand_log(log(sqrt(x/(y**4*z))), force=True) - (Rational(1, 2)*log(x) - 2*log(y) - Rational(1, 2)*log(z))) == 0))
res.append(("4d", simplify(3*log(x, 2) - 4*log(y, 2) + log(5, 2) - log(5*x**3/y**4, 2)) == 0))
res.append(("4e = ln 45", simplify(2*log(6) - log(4) + Rational(1, 2)*log(25) - log(45)) == 0 and close(2*1.7918 - 1.3863 + 0.5*3.2189, 3.8067, 5e-4) and close(ln(45), 3.8067, 5e-5)))
res.append(("4f log_7 200 ≈ 2.7228", close(ln(200)/ln(7), 2.7228, 5e-5) and close(ln(200), 5.2983, 5e-5) and close(ln(7), 1.9459, 5e-5)))
res.append(("4f log_0.5 10 ≈ -3.3219", close(ln(10)/ln(0.5), -3.3219, 5e-5) and close(2**3.3219, 10, 0.001)))
res.append(("4g (iii) log8/log2 = 3", close(log10(8)/log10(2), 3, 1e-12)))
res.append(("4g (i) counterexample x=5: log10 vs log5+log5", not close(log10(10), 2*log10(5), 1e-6)))
res.append(("4h increase = 10 log 2 ≈ 3.01", simplify(10*log(2*I/I0, 10) - 10*log(I/I0, 10) - 10*log(2, 10)) == 0 and close(10*log10(2), 3.01, 0.005)))
# Property statements and wording checked against Foerster-AT §6-10 p. 276 (PROPERTIES OF LOGARITHMS box) and §6-11 p. 283 (CHANGE-OF-BASE PROPERTY); Blakely-ACA §11.2 change-of-base formula.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
