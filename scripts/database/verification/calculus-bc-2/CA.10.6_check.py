from sympy import *
import math
n = symbols('n', positive=True)
x = symbols('x', positive=True)
R = Rational
out = []
def L(expr):
    return limit(expr, n, oo)
# Example A
sA = math.fsum(math.cos(k)**2/k**3 for k in range(1, 101))
z3 = float(zeta(3))
print("  A s100 =", sA, " zeta(3) =", z3)
out.append(("A s100 ~ 0.367 < 1.202", abs(sA - 0.367) < 5e-4 and abs(z3 - 1.202) < 5e-4 and sA < z3))
out.append(("A bound holds n<=10^4", all(0 <= math.cos(k)**2/k**3 <= 1/k**3 for k in range(1, 10001))))
# Example B
out.append(("B ln n < n (n=2..10^5)", all(math.log(k) < k for k in range(2, 100001))))
g = x - log(x)
out.append(("B g(1)=1, g'>0 for x>1", g.subs(x, 1) == 1 and simplify(diff(g, x) - (1 - 1/x)) == 0))
# Example C
out.append(("C discriminant < 0", (-3)**2 - 4*1*5 < 0))
out.append(("C terms > 1/n^2 for n>=2", all(R(1, k*k - 3*k + 5) > R(1, k*k) for k in range(2, 200))))
out.append(("C LCT limit 1", L(n**2/(n**2 - 3*n + 5)) == 1))
out.append(("C a100", 100**2 - 300 + 5 == 9705 and abs(1/9705 - 1.03e-4) < 0.005e-4))
mm = symbols('m', integer=True, positive=True)
print("  C sum numeric:", N(Sum(1/(mm**2 - 3*mm + 5), (mm, 1, oo)), 6))
# Example D
out.append(("D LCT limit 1", L(((2**n + n)/(5**n - 3))/((R(2, 5))**n)) == 1))
out.append(("D n/2^n -> 0", L(n/2**n) == 0))
out.append(("D 5^n - 3 >= 2", all(5**k - 3 >= 2 for k in range(1, 50))))
# Mistakes
out.append(("M bad choice ratio -> oo", L((sqrt(n)/(n**2 + 1))/(1/n**2)) == oo))
out.append(("M good choice ratio -> 1", L((sqrt(n)/(n**2 + 1))/(n**R(-3, 2))) == 1))
# Practice
out.append(("(a) bound", all(R(1, k**3 + 7) < R(1, k**3) for k in range(1, 100))))
out.append(("(b) bound", all(R(3, 2*k + 1) >= R(1, k) for k in range(1, 1000)) and L(3*n/(2*n + 1)) == R(3, 2)))
out.append(("(c) bound", all(R(5**k, 6**k + 1) < R(5, 6)**k for k in range(1, 60))))
out.append(("(d) positive & LCT", all(k**4 - k + 2 > 0 for k in range(1, 100)) and L(n**2*(n**2 + 1)/(n**4 - n + 2)) == 1))
out.append(("(e) LCT", L((sqrt(n)/(n + 4))/(1/sqrt(n))) == 1))
out.append(("(f) bound", all(0 < R(3 + (-1)**k, k*k) <= R(4, k*k) for k in range(1, 500))))
out.append(("(g) LCT 1/2", L(n**R(3, 2)/sqrt(4*n**3 + n)) == R(1, 2)))
out.append(("(h) wrong direction", all(R(1, k*k - 2) > R(1, k*k) for k in range(2, 100))))
out.append(("(h) LCT 1", L(n**2/(n**2 - 2)) == 1))
for name, ok in out:
    print(name, ok)
