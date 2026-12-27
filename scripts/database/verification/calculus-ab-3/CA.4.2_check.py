from sympy import *
t = symbols('t', real=True)
out = []
def sign(v): return '+' if v > 0 else '-' if v < 0 else '0'
def chart(s, cuts, tmax):
    v, a = diff(s, t), diff(s, t, 2)
    pts = sorted(set([0] + cuts + [tmax]))
    res = []
    for lo, hi in zip(pts, pts[1:]):
        m = (lo + hi)/2
        res.append((sign(v.subs(t, m)), sign(a.subs(t, m))))
    return res
# A
s = t**3 - 9*t**2 + 24*t
v = diff(s, t); a = diff(s, t, 2)
out.append(("A derivs", expand(v - 3*(t - 2)*(t - 4)) == 0 and expand(a - (6*t - 18)) == 0))
out.append(("A zeros", solve(v, t) == [2, 4] and solve(a, t) == [3]))
out.append(("A chart", chart(s, [2, 3, 4], 6) == [('+', '-'), ('-', '-'), ('-', '+'), ('+', '+')]))
out.append(("A check", s.subs(t, 2) == 20 and s.subs(t, 4) == 16))
# B
h = 6 + 48*t - 16*t**2
v = diff(h, t)
out.append(("B max", solve(v, t) == [Rational(3, 2)] and h.subs(t, Rational(3, 2)) == 42))
out.append(("B 38ft", sorted(solve(h - 38, t)) == [1, 2] and v.subs(t, 1) == 16 and v.subs(t, 2) == -16 and diff(h, t, 2) == -32))
# C: piecewise velocity
vC = Piecewise((2*t, t <= 2), (8 - 2*t, t <= 5), (-2, t <= 7), (2*t - 16, True))
cont = [vC.subs(t, 2) == 4, (8 - 2*t).subs(t, 2) == 4, (8 - 2*t).subs(t, 5) == -2, (2*t - 16).subs(t, 7) == -2, (2*t - 16).subs(t, 8) == 0]
out.append(("C continuity", all(cont)))
sgns = []
for lo, hi in [(0, 2), (2, 4), (4, 5), (5, 7), (7, 8)]:
    m = Rational(lo + hi, 2)
    vv = vC.subs(t, m); aa = diff(vC, t).subs(t, m)
    sgns.append((sign(vv), sign(aa)))
out.append(("C signs", sgns == [('+', '+'), ('+', '-'), ('-', '-'), ('-', '0'), ('-', '+')] and solve(8 - 2*t, t) == [4]))
# practice
s = t**2 - 8*t + 12
out.append(("a", diff(s, t) == 2*t - 8 and diff(s, t, 2) == 2 and solve(diff(s, t), t) == [4]))
s = 2*t**3 - 21*t**2 + 60*t
v = diff(s, t); a = diff(s, t, 2)
out.append(("b", expand(v - 6*(t - 2)*(t - 5)) == 0 and solve(a, t) == [Rational(7, 2)]
            and chart(s, [2, Rational(7, 2), 5], 7) == [('+', '-'), ('-', '-'), ('-', '+'), ('+', '+')]))
out.append(("c", v.subs(t, 3) == -12 and a.subs(t, 3) == -6))
s = 4*cos(pi*t/2)
v = diff(s, t); a = diff(s, t, 2)
zs = [z for z in solve(v, t) if 0 < z < 4]
out.append(("d", zs == [2] and v.subs(t, 1.9) < 0 and v.subs(t, 2.1) > 0 and simplify(v.subs(t, Rational(5, 2)) - sqrt(2)*pi) == 0
            and simplify(a.subs(t, Rational(5, 2)) - sqrt(2)*pi**2/2) == 0))
h = 40 + 15*t - Rational(49, 10)*t**2
v = diff(h, t)
tm = solve(v, t)[0]
tg = max(solve(h, t))
out.append(("e", abs(float(tm) - 1.531) < 5e-4 and abs(float(h.subs(t, tm)) - 51.5) < 0.05 and abs(float(tg) - 4.772) < 5e-4
            and simplify(v.subs(t, tg) + sqrt(1009)) == 0 and abs(float(sqrt(1009)) - 31.8) < 0.05))
vF = Piecewise((2*t - 3, t <= 3), (3, t <= 6), (15 - 2*t, True))
out.append(("f continuity", (2*t - 3).subs(t, 3) == 3 and (15 - 2*t).subs(t, 6) == 3))
sp = []
for lo, hi in [(0, 1.5), (1.5, 3), (3, 6), (6, 7.5), (7.5, 9)]:
    m = (lo + hi)/2
    sp.append(sign(vF.subs(t, m)) == sign(diff(vF, t).subs(t, m)) and sign(vF.subs(t, m)) != '0')
out.append(("f", solve(2*t - 3, t) == [Rational(3, 2)] and solve(15 - 2*t, t) == [Rational(15, 2)] and sp == [False, True, False, False, True]))
out.append(("g", sign(-4) != sign(3) and abs(-4) == 4))
s = t**3 - 12*t + 5
crit = [z for z in solve(diff(s, t), t) if 0 < z < 3]
dist = abs(s.subs(t, 2) - s.subs(t, 0)) + abs(s.subs(t, 3) - s.subs(t, 2))
out.append(("h", crit == [2] and s.subs(t, 3) - s.subs(t, 0) == -9 and dist == 23))
for n, ok in out: print(n, ok)
