from sympy import *
t = symbols('t')
out = []
def rate(expr_of_t, at):
    """differentiate an expression built from functions of t, then substitute the instant's values"""
    d = diff(expr_of_t, t)
    for k, v in at.items():
        d = d.subs(k, v)
    return simplify(d)
r, l, w, x, y, s, h, P, V, D = [Function(n)(t) for n in 'r l w x y s h P V D'.split()]
dr, dl, dw, dx, dy, ds, dh = [diff(f, t) for f in (r, l, w, x, y, s, h)]
# A
A = pi*r**2
val = rate(A, {dr: 3, r: 10})
out.append(("A", val == 60*pi and abs(float(60*pi) - 188.5) < 0.05))
out.append(("A numeric", abs(float(pi*(10.003**2 - 100))/0.001 - float(60*pi)) < 0.05 and abs(10.003**2 - 100 - 0.0600) < 1e-4))
# B
val = rate(l*w, {dl: 2, dw: -1, l: 12, w: 5})
out.append(("B", val == -2 and abs(12.02*4.99 - 59.9798) < 1e-9 and abs((12.02*4.99 - 60)/0.01 + 2.02) < 1e-9))
# C: solve the differentiated equation for dy/dt
U = symbols('U')
eq = diff(x**2 + 4*y**2 - 20, t).subs({dx: -2, dy: U}).subs({x: 4, y: 1})
sol = solve(eq, U)
out.append(("C", (16 + 4 == 20) and sol == [2] and (-Rational(4, 4))*(-2) == 2))
# practice
out.append(("a", rate(s**3, {ds: Rational(1, 2), s: 4}) == 24))
out.append(("b", rate(4*pi*r**2, {dr: Rational(2, 10), r: 5}) == 8*pi))
eq = diff(x*y - 20, t).subs({dx: -3, dy: U}).subs({x: 4, y: 5})
out.append(("c", 4*5 == 20 and solve(eq, U) == [Rational(15, 4)]))
out.append(("d", rate(x**2 + 3*x, {dx: 2, x: 1}) == 10))
out.append(("e", rate(sqrt(x**2 + y**2), {dx: 3, dy: -4, x: 6, y: 8}) == Rational(-14, 10)))
val = rate(pi*r**2*h, {dr: Rational(1, 2), dh: -1, r: 3, h: 10})
out.append(("f", val == 21*pi and abs(float(21*pi) - 66.0) < 0.05))
eq = diff(P*V - 400, t).subs({diff(V, t): -2, diff(P, t): U}).subs({V: 50, P: 8})
out.append(("g", 8*50 == 400 and solve(eq, U) == [Rational(32, 100)]))
v5 = rate(Rational(4, 3)*pi*r**3, {dr: Rational(1, 10), r: 5}); v10 = rate(Rational(4, 3)*pi*r**3, {dr: Rational(1, 10), r: 10})
out.append(("h", v5 == 10*pi and v10 == 40*pi and abs(float(10*pi) - 31.4) < 0.05 and abs(float(40*pi) - 125.7) < 0.05))
for n, ok in out: print(n, ok)
