from sympy import symbols, limit, sqrt, sin, cos, exp, pi, Rational, root, cbrt, simplify, I, im
x, t = symbols('x t', real=True)
def p(label, ok): print(label, bool(ok))

p("A -11/4", limit((2*x**3 + 5*x - 4) / (x**2 + 3), x, -1) == Rational(-11, 4))
# Example B with stand-in functions f = x+1, g = 1-x (limits 4 and -2 at 3)
f, g = x + 1, 1 - x
p("B stand-ins have limits 4, -2", limit(f, x, 3) == 4 and limit(g, x, 3) == -2)
p("B (i) 14", limit(3*f - g, x, 3) == 14)
p("B (ii) -2", limit(f / g, x, 3) == -2)
p("B (iii) -4", limit(sqrt(f) * g, x, 3) == -4)
p("C sqrt -> 4", limit(sqrt(3*x**2 + 4), x, 2) == 4)
p("C trig -> 3/2", limit(2*sin(x) + cos(2*x), x, pi/6) == Rational(3, 2))
p("C table", abs(float(sqrt(3*2.01**2 + 4)) - 4.015) < 5e-4 and abs(float(sqrt(3*1.99**2 + 4)) - 3.985) < 5e-4)
p("D left 3", limit(x**2 - 1, x, 2, '-') == 3)
p("D right 3", limit(2*x - 1, x, 2, '+') == 3)
p("D at 5 -> 9", limit(2*x - 1, x, 5) == 9)
p("D table", abs(1.99**2 - 1 - 2.9601) < 1e-9 and abs(2*2.01 - 1 - 3.02) < 1e-9)
# Practice
p("(a) 14", limit(x**3 - 2*x**2 + 5, x, 3) == 14)
p("(b) 1/3", limit((x**2 + 3*x) / (x - 4), x, -2) == Rational(1, 3))
F, G = x - 4, 4 + x   # stand-ins with limits -3 and 5 at x = 1
p("(c) stand-ins", limit(F, x, 1) == -3 and limit(G, x, 1) == 5)
p("(c) 5", limit(F*G + 4*G, x, 1) == 5)
p("(c) -8", limit((G - F) / (2*F + G), x, 1) == -8)
p("(d) 3", limit(cbrt(x**2 + 2), x, 5) == 3)
p("(e) 1", limit((exp(x) + cos(x)) / (x + 2), x, 0) == 1)
p("(f) left 2", limit(sqrt(x + 2), x, 2, '-') == 2)
p("(f) right 2", limit(x**2 - 2, x, 2, '+') == 2)
# (g) changed to sqrt(x - 3) at x -> 1: x - 3 is negative near 1, so sqrt is not real on a neighborhood of 1
p("(g) x-3 < 0 on (0.5, 1.5), inside limit -2", all((v - 3) < 0 for v in [0.5 + k/100 for k in range(1, 100)]) and limit(x - 3, x, 1) == -2)
p("(g) sqrt(x-3) not real near 1", all(im(sqrt(v - 3)) != 0 for v in [Rational(9, 10), 1, Rational(11, 10)]))
T = 70 + 140 / (Rational(1, 4)*t**2 + 1)
p("(h) 84", limit(T, t, 6) == 84)
