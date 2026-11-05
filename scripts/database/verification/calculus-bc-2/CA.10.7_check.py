from sympy import *
import math
n = symbols('n', positive=True)
x = symbols('x', positive=True)
R = Rational
out = []
def L(e):
    return limit(e, n, oo)
# number line figure: alternating harmonic partial sums and ln 2
sh = [sum((-1)**(k + 1)/k for k in range(1, m + 1)) for m in range(1, 6)]
out.append(("fig partial sums", [round(v, 4) for v in sh] == [1, 0.5, 0.8333, 0.5833, 0.7833]))
out.append(("fig L = ln 2", abs(math.log(2) - 0.6931) < 5e-5))
# Example A
sA = [sum((-1)**(k + 1)/(2*k - 1) for k in range(1, m + 1)) for m in range(1, 5)]
out.append(("A partial sums", [round(v, 3) for v in sA] == [1, 0.667, 0.867, 0.724]))
k = symbols('k', integer=True, positive=True)
out.append(("A sum pi/4", simplify(summation((-1)**(k + 1)/(2*k - 1), (k, 1, oo)) - pi/4) == 0 and abs(math.pi/4 - 0.785) < 5e-4))
out.append(("A limit", L(1/(2*n - 1)) == 0))
# Example B
f = log(x)/x
out.append(("B limit 0", limit(f, x, oo) == 0))
out.append(("B f'", simplify(diff(f, x) - (1 - log(x))/x**2) == 0))
out.append(("B decreasing n>=3", all(math.log(m)/m >= math.log(m + 1)/(m + 1) for m in range(3, 20000))))
out.append(("B u2<u3", math.log(2)/2 < math.log(3)/3))
us = [round(math.log(m)/m, 3) for m in (2, 3, 4, 5)]
out.append(("B values", us == [0.347, 0.366, 0.347, 0.322]))
# Example C
out.append(("C limit 1/3", L((n + 2)/(3*n)) == R(1, 3)))
out.append(("C sizes > 1/3", all(R(m + 2, 3*m) > R(1, 3) for m in range(1, 1000))))
# Example D
out.append(("D cos(n pi)", all(cos(m*pi) == (-1)**m for m in range(1, 10))))
out.append(("D first terms", [cos(m*pi)/(m**2 + 1) for m in (1, 2, 3, 4)] == [R(-1, 2), R(1, 5), R(-1, 10), R(1, 17)]))
# Mistakes: signs of sin n
out.append(("M sin signs", [1 if math.sin(m) > 0 else -1 for m in range(1, 8)] == [1, 1, 1, -1, -1, -1, 1]))
# Practice
out.append(("(a)", L(n**R(-1, 3)) == 0))
fb = x/(x**2 + 4)
out.append(("(b) f'", simplify(diff(fb, x) - (4 - x**2)/(x**2 + 4)**2) == 0))
out.append(("(b) values", R(1, 5) == R(1, 5) and R(2, 8) == R(1, 4) and abs(3/13 - 0.231) < 5e-4))
out.append(("(b) nonincreasing n>=2", all(R(m, m*m + 4) >= R(m + 1, (m + 1)**2 + 4) for m in range(2, 2000))))
out.append(("(b) limit", L(n/(n**2 + 4)) == 0))
out.append(("(c)", L((2*n + 1)/(n + 4)) == 2))
out.append(("(d)", L(1/sqrt(n + 3)) == 0 and all(cos(m*pi) == (-1)**m for m in range(1, 6))))
out.append(("(e)", L(exp(1/n)) == 1))
out.append(("(f) ratio", simplify(((n + 1)/2**(n + 1))/(n/2**n) - (n + 1)/(2*n)) == 0))
out.append(("(f) nonincreasing", all(R(m, 2**m) >= R(m + 1, 2**(m + 1)) for m in range(1, 200)) and R(1, 2) == R(2, 4)))
out.append(("(f) limit", L(n/2**n) == 0))
out.append(("(g) decreasing positive", all(0 < math.sin(math.pi/(m + 1)) < math.sin(math.pi/m) for m in range(2, 5000))))
out.append(("(g) limit", L(sin(pi/n)) == 0))
out.append(("(h) I", L(1/sqrt(n)) == 0))
out.append(("(h) II", L(n/(n + 1)) == 1))
out.append(("(h) III", L(1/log(n)) == 0 and all(1/math.log(m) > 1/math.log(m + 1) > 0 for m in range(2, 5000))))
for name, ok in out:
    print(name, ok)
