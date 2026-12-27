from sympy import symbols, limit, sqrt, sin, cos, Rational, solve, Eq, oo, simplify
import math
x, a, b, k, c = symbols('x a b k c', real=True)
def p(label, ok): print(label, bool(ok))

f = (x**3 - 8)/(x**2 - 4)
p("A limit at 2 = 3", limit(f, x, 2) == 3)
p("A infinite at -2", limit(f, x, -2, '+') in (oo, -oo) and limit(f, x, -2, '-') in (oo, -oo))
p("A samples", abs(float(f.subs(x, 1.99)) - 2.9925) < 5e-5 and abs(float(f.subs(x, 2.01)) - 3.0075) < 5e-5)
B = (1 - cos(2*x))/x**2
p("B limit 2", limit(B, x, 0) == 2)
p("B identity", simplify(1 - cos(2*x) - 2*sin(x)**2) == 0)
p("B aside: lim sin(3x)/x = 3; lim sin(ax)/x = a", limit(sin(3*x)/x, x, 0) == 3 and simplify(limit(sin(a*x)/x, x, 0) - a) == 0)
p("B sample", abs((1 - math.cos(0.02))/0.0001 - 1.99993) < 5e-6)
p("C a = 1", solve(Eq(a*4 + 1, 6 - a), a) == [1])
sol = solve([Eq(b*4, 8), Eq(1 + a, b)], [a, b])
p("D a=1, b=2", sol == {a: 1, b: 2})
# Practice
p("(a) 3", limit((x**2 - 7*x + 10)/(x - 5), x, 5) == 3)
p("(b) 1/6", limit((sqrt(x + 9) - 3)/x, x, 0) == Rational(1, 6))
p("(c) 1/2", limit((1 - cos(x))/(x*sin(x)), x, 0) == Rational(1, 2))
d = (x + 1)/(x**2 - 1)
p("(d) removable at -1 with -1/2", limit(d, x, -1) == Rational(-1, 2))
p("(d) infinite at 1", limit(d, x, 1, '+') == oo and limit(d, x, 1, '-') == -oo)
p("(e) k = -1/3", solve(Eq(2*k + 5, 4 - k), k) == [Rational(-1, 3)])
p("(f) lim sin(ax)/x = a (a=6)", limit(sin(6*x)/x, x, 0) == 6)
sol = solve([Eq(4*1 - 1, a + b), Eq(4*a + b, 2*2 + 11)], [a, b])
p("(g) a=4, b=-1", sol == {a: 4, b: -1})
p("(h) c = 3", solve(Eq(Rational(1, 5)*10, c - Rational(1, 100)*(10 - 20)**2), c) == [3])
