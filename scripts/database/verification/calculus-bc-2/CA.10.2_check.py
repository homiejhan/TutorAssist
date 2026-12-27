from sympy import *
from fractions import Fraction as F
import math
n, x = symbols('n x', positive=True)
k = symbols('k', integer=True, positive=True)
R = Rational
out = []
# Example A
s = lambda m: R(5*m, 2*m + 1)
out.append(("A a1", s(1) == R(5, 3)))
an = simplify(5*n/(2*n + 1) - 5*(n - 1)/(2*n - 1))
out.append(("A an formula", simplify(an - 5/(4*n**2 - 1)) == 0))
out.append(("A numerator", expand(5*n*(2*n - 1) - 5*(n - 1)*(2*n + 1)) == 5))
out.append(("A sum", limit(5*n/(2*n + 1), n, oo) == R(5, 2)))
out.append(("A check a1+a2=s2", R(5, 3) + R(5, 15) == 2 == s(2)))
out.append(("A partial sums of 5/(4k^2-1) match", all(sum(R(5, 4*j*j - 1) for j in range(1, m + 1)) == s(m) for m in range(1, 30))))
# Example B
sB = [sum(3*(-1)**(j + 1) for j in range(1, m + 1)) for m in range(1, 9)]
out.append(("B partial sums", sB == [3, 0, 3, 0, 3, 0, 3, 0]))
# Example C
out.append(("C(i) limit", limit((2*n**2 + 1)/(5*n**2 - n), n, oo) == R(2, 5)))
out.append(("C(ii) limit", limit(exp(1/n), n, oo) == 1))
s100 = sum((2*j*j + 1)/(5*j*j - j) for j in range(1, 101))
s1000 = sum((2*j*j + 1)/(5*j*j - j) for j in range(1, 1001))
print("  s100, s1000 =", s100, s1000)
out.append(("C s100~40.8", abs(s100 - 40.8) < 0.05))
out.append(("C s1000~401.0", abs(s1000 - 401.0) < 0.05))
# Example D
H = lambda m: sum(F(1, j) for j in range(1, m + 1))
out.append(("D s8 = 761/280", H(8) == F(761, 280)))
out.append(("D s8 > 2.5", H(8) > F(5, 2) and abs(float(H(8)) - 2.72) < 0.005))
out.append(("D s16 > 3, ~3.38", H(16) > 3 and abs(float(H(16)) - 3.38) < 0.005))
out.append(("D s_{2^k} > 1 + k/2 (k=1..12)", all(H(2**kk) > 1 + F(kk, 2) for kk in range(2, 13))))
# Practice
term_a = lambda j: F(2, (2*j - 1)*(2*j + 1))
sa = [sum(term_a(j) for j in range(1, m + 1)) for m in range(1, 5)]
out.append(("(a) s1..s4", sa == [F(2, 3), F(4, 5), F(6, 7), F(8, 9)]))
out.append(("(a) s_n formula (n<=40)", all(sum(term_a(j) for j in range(1, m + 1)) == F(2*m, 2*m + 1) for m in range(1, 41))))
out.append(("(a) sum 1", limit(2*n/(2*n + 1), n, oo) == 1))
sb = lambda m: F(3*m - 1, m + 4)
out.append(("(b) a1", sb(1) == F(2, 5)))
out.append(("(b) a2", sb(2) - sb(1) == F(13, 30)))
out.append(("(b) sum", limit((3*n - 1)/(n + 4), n, oo) == 3))
out.append(("(c)", limit((4*n - 3)/(7*n + 2), n, oo) == R(4, 7)))
out.append(("(d)", limit(log((3*n + 1)/n), n, oo) == log(3) and abs(math.log(3) - 1.10) < 0.005))
out.append(("(e) |a_n| -> 1/2", limit(n/(2*n + 5), n, oo) == R(1, 2)))
out.append(("(f) -> 0", limit(n**2/(n**3 + 1), n, oo) == 0))
out.append(("(g)", 5*6 + 2*(-4) == 22 and 6 - 1.5 == 4.5))
out.append(("(h) s_n >= sqrt n (n<=200)", all(sum(1/math.sqrt(j) for j in range(1, m + 1)) >= math.sqrt(m) - 1e-12 for m in range(1, 201))))
out.append(("(h) sqrt n -> oo", limit(sqrt(n), n, oo) == oo))
for name, ok in out:
    print(name, ok)
