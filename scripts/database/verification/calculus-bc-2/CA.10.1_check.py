from sympy import *
n, x = symbols('n x', positive=True, integer=False)
N = symbols('N', positive=True, integer=True)
oo_ = oo
R = Rational

def seqlim(expr):
    return limit(expr, n, oo)

out = []
# Example A
a = lambda k: R(3*k**2 - 5, 2*k**2 + k)
out.append(("A terms", [a(1), a(2), a(3), a(4)] == [R(-2, 3), R(7, 10), R(22, 21), R(43, 36)]))
out.append(("A limit", seqlim((3*n**2 - 5)/(2*n**2 + n)) == R(3, 2)))
out.append(("A a100", abs(float(a(100)) - 1.4923) < 1e-4))
# Example B
b = [None, R(2)]
for k in range(2, 9):
    b.append(R(1, 2)*b[-1] + 3)
out.append(("B terms", b[1:6] == [2, 4, 5, R(11, 2), R(23, 4)]))
expl = lambda k: 6 - 4*R(1, 2)**(k - 1)
out.append(("B explicit matches 8 terms", all(expl(k) == b[k] for k in range(1, 9))))
out.append(("B graph points", [float(v) for v in b[1:9]] == [2, 4, 5, 5.5, 5.75, 5.875, 5.9375, 5.96875]))
out.append(("B limit", seqlim(6 - 4*Rational(1, 2)**(n - 1)) == 6))
# Example C
out.append(("C limit", limit(x**2/exp(x), x, oo) == 0))
out.append(("C a10", abs(100/exp(10.0) - 0.0045) < 5e-5 if False else abs(float(100/E**10) - 0.0045) < 5e-5))
out.append(("C a20", abs(float(400/E**20) - 8.2e-7) < 0.05e-7))
# Example D
out.append(("D c->0", seqlim(5/sqrt(n)) == 0))
out.append(("D |d|->2", seqlim(2*n/(n + 3)) == 2))
d = lambda k: (-1)**k*R(2*k, k + 3)
out.append(("D d99,d100", abs(float(d(99)) + 1.94) < 0.01 and abs(float(d(100)) - 1.94) < 0.01))
# Practice
pa = lambda k: R(k - 1, k**2 + 1)
out.append(("(a)", [pa(1), pa(2), pa(3), pa(4), pa(10)] == [0, R(1, 5), R(1, 5), R(3, 17), R(9, 101)]))
u = [None, 3]
for k in range(2, 6):
    u.append(2*u[-1] - 1)
out.append(("(b) terms", u[1:] == [3, 5, 9, 17, 33]))
out.append(("(b) formula", all(u[k] == 2**k + 1 for k in range(1, 6)) and simplify(2*(2**(N - 1) + 1) - 1 - (2**N + 1)) == 0))
out.append(("(b) diverges", seqlim(2**n + 1) == oo))
out.append(("(c)", seqlim((5*n - 2*n**3)/(4*n**3 + 7)) == R(-1, 2)))
out.append(("(d)", seqlim(sqrt(9*n**2 + 1)/(2*n - 5)) == R(3, 2)))
out.append(("(e) bounds", seqlim((n - 1)/(2*n)) == R(1, 2) and seqlim((n + 1)/(2*n)) == R(1, 2)))
import math
out.append(("(e) numeric", abs((10**6 + math.sin(10**6))/(2*10**6) - 0.5) < 1e-5))
out.append(("(f)", limit(log(x)**2/x, x, oo) == 0))
out.append(("(g) |a|->0 (Absolute Value Thm)", limit(3*Rational(9, 10)**x, x, oo) == 0))
out.append(("(g) |b|->4", seqlim(4*n**2/(n**2 + 1)) == 4))
P = [None, R(1000)]
for k in range(2, 4):
    P.append(R(7, 10)*P[-1] + 600)
out.append(("(h) P2,P3", P[2] == 1300 and P[3] == 1510))
out.append(("(h) formula", all(2000 - 1000*R(7, 10)**(k - 1) == P[k] for k in range(1, 4))))
out.append(("(h) limit", seqlim(2000 - 1000*Rational(7, 10)**(n - 1)) == 2000))
out.append(("(h) equilibrium", R(3, 10)*2000 == 600))
for name, ok in out:
    print(name, ok)
