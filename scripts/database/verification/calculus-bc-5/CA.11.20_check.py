from sympy import *
x, t, u = symbols('x t u')
n = symbols('n', integer=True, nonnegative=True)
def ser(f, N): return series(f, x, 0, N).removeO()
# A
print('A', expand(ser(sqrt(1 + x), 4) - (1 + x/2 - x**2/8 + x**3/16)) == 0, binomial(Rational(1, 2), 3) == Rational(1, 16),
      round(float(1 + 0.105 - 0.0055125 + 0.0005788), 5) == 1.10007, abs(1 + 0.21/2 - 0.21**2/8 + 0.21**3/16 - (1 + 0.105 - 0.0055125 + 0.0005788)) < 1e-6)
# B
s = ser((1 - 2*x)**-3, 6)
print('B', all(s.coeff(x, m) == Rational((m + 1)*(m + 2), 2)*2**m for m in range(6)), [s.coeff(x, m) for m in range(4)] == [1, 6, 24, 80],
      all(binomial(-3, m) == (-1)**m*Rational((m + 1)*(m + 2), 2) for m in range(8)))
print('B check', all(Rational((m + 2)*(m + 1)*2**(m + 2), 8) == Rational((m + 1)*(m + 2), 2)*2**m for m in range(8)))
# C
s = ser(cbrt(8 + x), 4)
print('C', expand(s - (2 + x/12 - x**2/288 + 5*x**3/20736)) == 0, binomial(Rational(1, 3), 2) == Rational(-1, 9), binomial(Rational(1, 3), 3) == Rational(5, 81),
      diff((8 + x)**Rational(1, 3), x).subs(x, 0) == Rational(1, 12))
# D
v3 = 2 + 1/12 - 1/288; v4 = v3 + 5/20736; tv = 9**(1/3)
print('D', round(v3, 6) == 2.079861, round(v4, 6) == 2.080102, round(5/20736, 5) == 0.00024, round(tv, 6) == 2.080084, abs(tv - v3) < 5/20736, round(abs(tv - v3), 5) == 0.00022, round(v3, 3) == 2.080)
# a
print('a', expand(ser(1/sqrt(1 + x), 4) - (1 - x/2 + Rational(3, 8)*x**2 - Rational(5, 16)*x**3)) == 0)
# b
print('b', expand(ser(asin(x), 9) - (x + x**3/6 + Rational(3, 40)*x**5 + Rational(5, 112)*x**7)) == 0)
# c
print('c', [binomial(4, m) for m in range(7)] == [1, 4, 6, 4, 1, 0, 0])
# d
s = ser((1 + x)**-2, 8)
print('d', all(s.coeff(x, m) == (-1)**m*(m + 1) for m in range(8)))
# e
print('e', expand(ser(sqrt(9 + x), 4) - (3 + x/6 - x**2/216 + x**3/3888)) == 0, simplify(sqrt(9 + x) - 3*sqrt(1 + x/9)) == 0)
# f
a3 = 5*(1 + Rational(1, 50) - Rational(1, 8)/625)
nt = 5*binomial(Rational(1, 2), 3)*Rational(1, 25)**3
print('f', a3 == 5 + Rational(1, 10) - Rational(1, 1000), a3 == Rational(5099, 1000), nt == Rational(1, 50000), float(nt) == 0.00002,
      abs(26**0.5 - float(a3)) < float(nt), round(26**0.5, 6) == 5.099020, 5*sqrt(1 + Rational(1, 25)) == sqrt(26))
# g: endpoint behavior checked numerically via partial sums / term limits
def terms(k, xv, N=4000):   # binom(k, m) x^m by the recurrence c_{m+1} = c_m (k - m)/(m + 1)
    c, out, kf = 1.0, [], float(k)
    for m in range(N):
        out.append(c*xv**m); c *= (kf - m)/(m + 1)
    return out
import math
tA = terms(Rational(3, 2), -1); tA1 = terms(Rational(3, 2), 1); tB1 = terms(Rational(-1, 2), 1); tBm = terms(Rational(-1, 2), -1, 4000)
print('g', abs(sum(tA) - 0) < 0.001, abs(sum(tA1) - 2**1.5) < 0.001, abs(sum(tB1) - 1/math.sqrt(2)) < 0.02, sum(tBm) > 50,
      abs(float(binomial(-2, 50))) == 51)
# h
est = 0.5 + 0.5**4/8 - 0.5**7/56
nxt = 0.5**10/160
from scipy.integrate import quad
tv = quad(lambda s: math.sqrt(1 + s**3), 0, 0.5)[0]
print('h', round(est, 6) == 0.507673, round(nxt, 7) == 0.0000061, abs(tv - est) < nxt, nxt < 0.0000062,
      expand(ser(sqrt(1 + x**3), 10) - (1 + x**3/2 - x**6/8 + x**9/16)) == 0)
