from sympy import *
t = symbols('t')
U = symbols('U')
out = []
def solve_rate(eq_expr, known, unknown, values):
    """differentiate eq_expr(t) = 0 w.r.t. t, replace derivatives (known + unknown -> U), then values; solve for U"""
    d = diff(eq_expr, t)
    rep = dict(known); rep[unknown] = U
    d = d.subs(rep).subs(values)
    return solve(d, U)
x, y, z, V, h, r, s, th, L, S = [Function(n)(t) for n in 'x y z V h r s th L S'.split()]
D = lambda f: diff(f, t)
# A ladder
sol = solve_rate(x**2 + y**2 - 169, {D(x): Rational(1, 2)}, D(y), {x: 5, y: 12})
out.append(("A", sqrt(169 - 25) == 12 and sol == [Rational(-5, 24)] and abs(float(Rational(5, 24)) - 0.208) < 5e-4))
y1 = (169 - 5.0005**2)**0.5
out.append(("A numeric", round(y1, 6) == 11.999792 and abs((12 - y1) - 0.000208) < 1e-6))
# B cone: V = pi/27 h^3
sol = solve_rate(V - pi/27*h**3, {D(V): 2}, D(h), {h: 6})
out.append(("B", simplify(sol[0] - 1/(2*pi)) == 0 and abs(float(1/(2*pi)) - 0.159) < 5e-4))
out.append(("B similar", simplify(Rational(1, 3)*pi*(h/3)**2*h - pi/27*h**3) == 0))
# B check keeping r: r = h/3, dr/dt = dh/dt/3, r=2 at h=6
Vr = Rational(1, 3)*pi*r**2*h
sol2 = solve(D(Vr).subs({D(r): U/3, D(h): U}).subs({r: 2, h: 6}) - 2, U)
out.append(("B check", simplify(sol2[0] - 1/(2*pi)) == 0))
# C shadow: 15/(x+s) = 6/s -> s = 2x/3
ss = solve(Eq(15*s, 6*(x + s)), s)
out.append(("C", ss == [2*x/3] and Rational(2, 3)*4 == Rational(8, 3) and 4 + Rational(8, 3) == Rational(20, 3) and Rational(15, 10) == Rational(6, 4)))
# D rocket: tan th = h/4
sol = solve_rate(tan(th) - h/4, {D(h): Rational(1, 2)}, D(th), {h: 3, th: atan(Rational(3, 4))})
out.append(("D", simplify(sol[0] - Rational(8, 100)) == 0))
out.append(("D alt", simplify(diff(atan(h/4), t).subs(D(h), Rational(1, 2)).subs(h, 3) - Rational(8, 100)) == 0))
# practice
sol = solve_rate(x**2 + y**2 - 625, {D(y): -Rational(3, 2)}, D(x), {x: 15, y: 20})
out.append(("a", sol == [2]))
sol = solve_rate(x**2 + y**2 - z**2, {D(x): 30, D(y): 40}, D(z), {x: 60, y: 80, z: 100})
out.append(("b", sol == [50]))
out.append(("c similar", simplify(Rational(1, 3)*pi*(h/4)**2*h - pi*h**3/48) == 0))
sol = solve_rate(V - pi*h**3/48, {D(V): 5}, D(h), {h: 8})
out.append(("c", simplify(sol[0] - 5/(4*pi)) == 0 and abs(float(5/(4*pi)) - 0.398) < 5e-4))
ss = solve(Eq(20*s, 5*(x + s)), s)
out.append(("d", ss == [x/3] and Rational(-3, 3) == -1))
sol = solve_rate(tan(th) - 60/x, {D(x): 4}, D(th), {x: 80, th: atan(Rational(60, 80))})
out.append(("e", simplify(sol[0] + Rational(24, 1000)) == 0))
sol = solve_rate(x**2 + 36 - L**2, {D(L): -Rational(3, 2)}, D(x), {x: 8, L: 10})
out.append(("f", sqrt(64 + 36) == 10 and sol == [Rational(-15, 8)]))
sol = solve_rate(S - 4*pi*r**2, {D(S): 8*pi}, D(r), {r: 2})
dV = diff(Rational(4, 3)*pi*r**3, t).subs(D(r), sol[0]).subs(r, 2)
out.append(("g", sol == [Rational(1, 2)] and simplify(dV - 8*pi) == 0))
sol = solve_rate(V - 4*pi*h, {D(V): -Rational(1, 2)}, D(h), {h: 3})
sol1 = solve_rate(V - 4*pi*h, {D(V): -Rational(1, 2)}, D(h), {h: 1})
out.append(("h", sol == sol1 and simplify(sol[0] + 1/(8*pi)) == 0 and abs(float(1/(8*pi)) - 0.0398) < 5e-5))
for n, ok in out: print(n, ok)
