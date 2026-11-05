from sympy import *
from fractions import Fraction as F
n = symbols('n', integer=True, positive=True)
R = Rational
out = []
def ssum(expr, start):
    return summation(expr, (n, start, oo))
# Example A
out.append(("A terms", [12*R(-1, 2)**k for k in (1, 2, 3)] == [-6, 3, R(-3, 2)]))
out.append(("A sum", simplify(ssum(12*R(-1, 2)**n, 1)) == -4))
ps = [sum(12*R(-1, 2)**k for k in range(1, m + 1)) for m in range(1, 9)]
out.append(("A partial sums for graph", [float(v) for v in ps] == [-6, -3, -4.5, -3.75, -4.125, -3.9375, -4.03125, -3.984375]))
out.append(("A wrong-a value 8", 12/(1 - R(-1, 2)) == 8))
# Example B
out.append(("B(i) terms", [R(3**(k + 1), 5**k) for k in (1, 2, 3)] == [R(9, 5), R(27, 25), R(81, 125)]))
out.append(("B(i) sum", simplify(ssum(3**(n + 1)/5**n, 1)) == R(9, 2)))
out.append(("B(i) s3", R(9, 5)*(1 - R(3, 5)**3)/(1 - R(3, 5)) == R(441, 125) == R(9, 5) + R(27, 25) + R(81, 125)))
out.append(("B(ii) terms/ratio", [R(4**k, 3**(k + 1)) for k in (0, 1, 2)] == [R(1, 3), R(4, 9), R(16, 27)] and R(4, 9)/R(1, 3) == R(4, 3)))
# Example C
out.append(("C tail", R(36, 1000)/(1 - R(1, 100)) == R(2, 55)))
out.append(("C value", R(2, 5) + R(2, 55) == R(24, 55)))
from decimal import Decimal, getcontext
getcontext().prec = 30
out.append(("C decimal", str(Decimal(24)/Decimal(55)).startswith("0.4363636363")))
# Example D
k = symbols('k')
out.append(("D partial fractions", simplify(apart(6/((2*k + 1)*(2*k + 3)), k) - (3/(2*k + 1) - 3/(2*k + 3))) == 0))
out.append(("D s_n formula", all(sum(F(6, (2*j + 1)*(2*j + 3)) for j in range(1, m + 1)) == 1 - F(3, 2*m + 3) for m in range(1, 40))))
out.append(("D sum", simplify(ssum(6/((2*n + 1)*(2*n + 3)), 1)) == 1))
out.append(("D s1", F(6, 15) == F(2, 5)))
# Mistakes box
out.append(("telescope skip 3/2", simplify(ssum(1/n - 1/(n + 2), 1)) == R(3, 2)))
# Practice
out.append(("(a)", simplify(ssum(5*R(2, 7)**(n - 1), 1)) == 7))  # n=0..oo shifted
out.append(("(b)", 8/(1 - R(-3, 4)) == R(32, 7) and [8*R(-3, 4)**j for j in range(4)] == [8, -6, R(9, 2), R(-27, 8)]))
out.append(("(c)", simplify(ssum(R(3, 4)**n, 2)) == R(9, 4)))
out.append(("(d) ratio", R(4**2, 3**4)/R(4, 27) == R(4, 3) and R(4, 3**3) == R(4, 27)))
out.append(("(e)", simplify(ssum((E/pi)**n, 1) - E/(pi - E)) == 0 and abs(float(E/(pi - E)) - 6.42) < 0.005 and abs(float(E/pi) - 0.865) < 0.0005))
out.append(("(f)", 2 + R(15, 100)/(1 - R(1, 100)) == R(71, 33) and str(Decimal(71)/Decimal(33)).startswith("2.151515")))
out.append(("(g) pf", simplify(apart(2/(k*(k + 2)), k) - (1/k - 1/(k + 2))) == 0))
out.append(("(g) s_n", all(sum(F(2, j*(j + 2)) for j in range(1, m + 1)) == 1 + F(1, 2) - F(1, m + 1) - F(1, m + 2) for m in range(1, 40))))
out.append(("(g) sum", simplify(ssum(2/(n*(n + 2)), 1)) == R(3, 2)))
dist = 16 + 2*sum(16*F(3, 4)**j for j in range(1, 400))
out.append(("(h) numeric", abs(float(dist) - 112) < 1e-9))
out.append(("(h) formula", 16 + 2*(12/(1 - R(3, 4))) == 112))
for name, ok in out:
    print(name, ok)
