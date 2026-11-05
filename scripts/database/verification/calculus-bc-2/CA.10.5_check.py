from sympy import *
import math
x, p = symbols('x p', positive=True)
n = symbols('n', positive=True)
R = Rational
out = []
# Key idea: integral of x^-p
out.append(("int p=2 -> 1", integrate(x**-2, (x, 1, oo)) == 1))
out.append(("int p=3/2 -> 2", integrate(x**R(-3, 2), (x, 1, oo)) == 2))
out.append(("int p=1/2 diverges", integrate(x**R(-1, 2), (x, 1, oo)) == oo))
out.append(("int p=1 diverges", integrate(1/x, (x, 1, oo)) == oo))
out.append(("int general p>1 = 1/(p-1)", simplify(integrate(x**(-3), (x, 1, oo)) - R(1, 2)) == 0))
# graph claims
H = lambda m: sum(1.0/k for k in range(1, m + 1))
out.append(("H4 > ln5", H(4) > math.log(5)))
out.append(("H4 - 1 < ln4", H(4) - 1 < math.log(4)))
out.append(("bounds ln(n+1) <= H_n <= 1+ln n, n<=5000", all(math.log(m + 1) <= H(m) <= 1 + math.log(m) + 1e-12 for m in range(1, 5001, 7))))
# Example A
out.append(("A(i) exponent", simplify(n*sqrt(n) - n**R(3, 2)) == 0))
out.append(("A(ii) exponent", simplify((n**3)**R(1, 4) - n**R(3, 4)) == 0))
# Example B
out.append(("B e^9 ~ 8103.1", abs(math.exp(9) - 8103.08) < 0.01 and math.ceil(math.exp(9)) == 8104))
s, k = 0.0, 0
while s <= 10:
    k += 1
    s += 1.0/k
print("  first n with H_n > 10:", k)
out.append(("B actual 12367", k == 12367))
# Example C
out.append(("C(i) split", simplify((n + 1)/n**3 - (1/n**2 + 1/n**3)) == 0))
out.append(("C(ii) split", simplify((n - 1)/n**2 - (1/n - 1/n**2)) == 0))
s1000 = math.fsum((m - 1)/m**2 for m in range(1, 1001))
s1e6 = math.fsum((m - 1)/m**2 for m in range(1, 10**6 + 1))
print("  C(ii) s1000, s1e6:", s1000, s1e6)
out.append(("C(ii) s1000 ~ 5.84", abs(s1000 - 5.84) < 0.005))
out.append(("C(ii) s1e6 ~ 12.75", abs(s1e6 - 12.75) < 0.005))
# Example D
out.append(("D rewrite", simplify(n**3/n**(2*p) - 1/n**(2*p - 3)) == 0))
out.append(("D condition p>2", solve(2*p - 3 > 1, p) == (p > 2) or str(solve(2*p - 3 > 1, p)) == '2 < p'))
out.append(("D boundary", (2*2 - 3) == 1 and (2*R(5, 2) - 3) == 2))
# Mistakes box
out.append(("sqrt n / n^2 = n^-3/2", simplify(sqrt(n)/n**2 - n**R(-3, 2)) == 0))
m_ = symbols('m', integer=True, positive=True)
out.append(("telescope to 1", summation(1/m_ - 1/(m_ + 1), (m_, 1, oo)) == 1))
out.append(("zeta(2)", summation(1/m_**2, (m_, 1, oo)) == pi**2/6 and abs(float(pi**2/6) - 1.645) < 5e-4))
# Practice
out.append(("(b) exponent", simplify((n**2)**R(1, 5) - n**R(2, 5)) == 0))
out.append(("(c) pi/3 > 1 ~1.047", float(pi/3) > 1 and abs(float(pi/3) - 1.047) < 5e-4))
out.append(("(d) exponent 5/6", simplify(sqrt(n)*n**R(1, 3) - n**R(5, 6)) == 0))
out.append(("(e) split", simplify((sqrt(n) + 1)/n**2 - (n**R(-3, 2) + n**-2)) == 0))
out.append(("(f) split", simplify((n**2 - 1)/n**3 - (1/n - 1/n**3)) == 0))
out.append(("(g) p<1", str(solve(3 - 2*p > 1, p)) in ('p < 1', '(0 < p) & (p < 1)')))
print("  (g) solve:", solve(3 - 2*p > 1, p))
out.append(("(h) bounds", abs(math.log(101) - 4.615) < 5e-4 and abs(1 + math.log(100) - 5.605) < 5e-4 and abs(H(100) - 5.187) < 5e-4))
out.append(("(h) e^5", abs(math.exp(5) - 148.4) < 0.05 and math.ceil(math.exp(5)) == 149))
s, k = 0.0, 0
while s <= 6:
    k += 1
    s += 1.0/k
print("  first n with H_n > 6:", k)
out.append(("(h) actual 227", k == 227))
for name, ok in out:
    print(name, ok)
