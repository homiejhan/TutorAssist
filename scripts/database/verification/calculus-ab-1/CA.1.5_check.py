from sympy import symbols, limit, sin, cos, tan, pi, Rational, Abs, simplify, expand, N, oo, rad
import math
x, th = symbols('x theta', real=True)
def p(label, ok): print(label, bool(ok))

# A
p("A bounds -> 4", limit(4*x - 4, x, 2) == 4 and limit(x**2, x, 2) == 4)
p("A order (x-2)^2", expand(x**2 - (4*x - 4) - (x - 2)**2) == 0)
# B
p("B limit 0 (sympy)", limit(x**3 * cos(2/x), x, 0) == 0)
p("B bounds -> 0", limit(Abs(x)**3, x, 0) == 0)
p("B sample", abs(0.001 * math.cos(20)) <= 0.001 and abs(abs(0.001 * math.cos(20)) - 0.0004) < 0.00005)
# C: inequality cos t < sin t / t < 1 on (0, pi/2), and the two limits
ts = [k * (math.pi / 2) / 200 for k in range(1, 200)]
p("C areas 1/2 sin < t/2 < 1/2 tan", all(0.5*math.sin(t) < t/2 < 0.5*math.tan(t) for t in ts))
p("C cos < sin/t < 1", all(math.cos(t) < math.sin(t)/t < 1 for t in ts))
p("C lim sin/t = 1", limit(sin(th)/th, th, 0) == 1)
p("C lim (cos-1)/t = 0", limit((cos(th) - 1)/th, th, 0) == 0)
p("C conjugate identity", simplify((cos(th) - 1)/th - (-(sin(th)/th) * sin(th)/(cos(th) + 1))) == 0)
p("C sample 0.1", abs(math.sin(0.1)/0.1 - 0.99833) < 5e-6 and abs(math.cos(0.1) - 0.99500) < 5e-6)
# D
p("D 5/3", limit(sin(5*x)/(3*x), x, 0) == Rational(5, 3))
p("D 0", limit((1 - cos(2*x))/x, x, 0) == 0)
p("D samples", abs(math.sin(0.05)/0.03 - 1.6660) < 5e-5 and abs((1 - math.cos(0.02))/0.01 - 0.0200) < 5e-5)
# degrees remark
p("degrees sin(1 deg)/1 ~ 0.01745", abs(math.sin(math.radians(1)) - 0.01745) < 5e-6)
# Practice
p("(a) 5", limit(2*x + 3, x, 1) == 5 and limit(x**2 + 4, x, 1) == 5 and expand(x**2 + 4 - (2*x + 3) - (x - 1)**2) == 0)
p("(b) 0", limit(x**2 * cos(3/x), x, 0) == 0)
p("(c) 3", limit(sin(6*x)/(2*x), x, 0) == 3)
p("(d) 2/7", limit(sin(2*x)/sin(7*x), x, 0) == Rational(2, 7))
p("(e) 3", limit(tan(3*x)/x, x, 0) == 3)
p("(f) 0", limit((1 - cos(3*x))/x, x, 0) == 0)
# (g) cos(1/x) at 1/(2 pi n) = 1, at 1/((2n+1) pi) = -1  (checked against Stewart-ET §2.2 oscillation discussion)
p("(g) values 1 and -1", all(cos(2*pi*n) == 1 and cos((2*n + 1)*pi) == -1 for n in range(1, 20)))
p("(h) bounds -> 3", limit(3 - 2*Abs(x - 4), x, 4) == 3 and limit(3 + 2*Abs(x - 4), x, 4) == 3)
