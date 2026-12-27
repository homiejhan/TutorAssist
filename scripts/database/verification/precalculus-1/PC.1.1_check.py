"""PC.1.1 checks: every example result and answer-key answer, recomputed from the problem."""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x', real=True)

def analyze(f, lo=-sp.oo, hi=sp.oo):
    d1, d2 = sp.diff(f, x), sp.diff(f, x, 2)
    crit = sorted(s for s in sp.solve(d1, x) if s.is_real and lo < s < hi)
    infl = sorted(s for s in sp.solve(d2, x) if s.is_real and lo < s < hi)
    return d1, d2, crit, infl

def sign_on(expr, a, b):
    # sign of expr at the midpoint of (a, b) (a or b may be infinite)
    if a == -sp.oo: t = b - 1
    elif b == sp.oo: t = a + 1
    else: t = (a + b) / 2
    return sp.sign(expr.subs(x, t))

out = []

# Example A: f = -x^3 + 3x^2 + 1
f = -x**3 + 3*x**2 + 1
d1, d2, crit, infl = analyze(f)
out.append(("A crit 0,2", crit == [0, 2]))
out.append(("A dec (-inf,0)", sign_on(d1, -sp.oo, 0) < 0))
out.append(("A inc (0,2)", sign_on(d1, 0, 2) > 0))
out.append(("A dec (2,inf)", sign_on(d1, 2, sp.oo) < 0))
out.append(("A rel min 1 at 0, rel max 5 at 2", f.subs(x, 0) == 1 and f.subs(x, 2) == 5))
out.append(("A inflection (1,3)", infl == [1] and f.subs(x, 1) == 3))
out.append(("A CU on (-inf,1), CD on (1,inf)", sign_on(d2, -sp.oo, 1) > 0 and sign_on(d2, 1, sp.oo) < 0))
vals = [f.subs(x, k) for k in [-1, 0, 1, 2, 3]]
out.append(("A table values 5,1,3,5,1", vals == [5, 1, 3, 5, 1]))
diffs = [vals[i+1] - vals[i] for i in range(4)]
out.append(("A unit-step changes -4,2,2,-4", diffs == [-4, 2, 2, -4]))
out.append(("A no absolute extrema (ends to +-inf)", sp.limit(f, x, -sp.oo) == sp.oo and sp.limit(f, x, sp.oo) == -sp.oo))
out.append(("A symmetry about (1,3)", sp.expand(f.subs(x, 1 + x) + f.subs(x, 1 - x)) == 6))

# Example B: cooling drink table
T = [90, 72, 59, 50, 44]
dT = [T[i+1] - T[i] for i in range(4)]
out.append(("B changes -18,-13,-9,-6", dT == [-18, -13, -9, -6]))
out.append(("B decreasing", all(d < 0 for d in dT)))
out.append(("B rate increasing -> concave up", all(dT[i+1] > dT[i] for i in range(3))))
out.append(("B rates per minute -3.6,-2.6,-1.8,-1.2", [F(d, 5) for d in dT] == [F(-18, 5), F(-13, 5), F(-9, 5), F(-6, 5)]))

# Example C: f = x^3 - 9x^2 + 24x on [0,6]
f = x**3 - 9*x**2 + 24*x
d1, d2, crit, infl = analyze(f, 0, 6)
out.append(("C crit 2,4", crit == [2, 4]))
out.append(("C inc (0,2),(4,6); dec (2,4)", sign_on(d1, 0, 2) > 0 and sign_on(d1, 2, 4) < 0 and sign_on(d1, 4, 6) > 0))
out.append(("C values f(0)=0 f(2)=20 f(4)=16 f(6)=36 f(3)=18",
            [f.subs(x, k) for k in [0, 2, 4, 6, 3]] == [0, 20, 16, 36, 18]))
vals = [f.subs(x, k) for k in [0, 2, 4, 6]]
out.append(("C abs max 36 at 6, abs min 0 at 0", max(vals) == 36 and min(vals) == 0))
out.append(("C inflection (3,18); CD (0,3), CU (3,6)", infl == [3] and sign_on(d2, 0, 3) < 0 and sign_on(d2, 3, 6) > 0))
# Example C check: 1-step changes
v = [f.subs(x, k) for k in range(7)]
out.append(("C table 0,16,20,18,16,20,36", v == [0, 16, 20, 18, 16, 20, 36]))

# Practice (a)-(c): g = -x^3 + 3x + 1
g = -x**3 + 3*x + 1
d1, d2, crit, infl = analyze(g)
out.append(("(a) dec (-inf,-1), inc (-1,1), dec (1,inf)",
            crit == [-1, 1] and sign_on(d1, -sp.oo, -1) < 0 and sign_on(d1, -1, 1) > 0 and sign_on(d1, 1, sp.oo) < 0))
out.append(("(b) rel min -1 at -1, rel max 3 at 1", g.subs(x, -1) == -1 and g.subs(x, 1) == 3))
out.append(("(c) inflection (0,1), CU (-inf,0), CD (0,inf)",
            infl == [0] and g.subs(x, 0) == 1 and sign_on(d2, -sp.oo, 0) > 0 and sign_on(d2, 0, sp.oo) < 0))

gv = [g.subs(x, k) for k in [-2, -1, 0, 1, 2]]
out.append(("(c) outputs 3,-1,1,3,-1 changes -4,2,2,-4", gv == [3, -1, 1, 3, -1] and [gv[i+1]-gv[i] for i in range(4)] == [-4, 2, 2, -4]))
out.append(("(b) ends: g->+inf as x->-inf, -inf as x->inf", sp.limit(g, x, -sp.oo) == sp.oo and sp.limit(g, x, sp.oo) == -sp.oo))

# (d) town population
P = [1200, 1290, 1400, 1530, 1680]
dP = [P[i+1] - P[i] for i in range(4)]
out.append(("(d) changes 90,110,130,150; increasing, concave up",
            dP == [90, 110, 130, 150] and all(d > 0 for d in dP) and all(dP[i+1] > dP[i] for i in range(3))))
# (e) braking car distance
D = [0, 22, 40, 54, 64]
dD = [D[i+1] - D[i] for i in range(4)]
out.append(("(e) changes 22,18,14,10; increasing, concave down",
            dD == [22, 18, 14, 10] and all(d > 0 for d in dD) and all(dD[i+1] < dD[i] for i in range(3))))

# (f) q = x^3 - 6x^2 + 9x + 1 on [0,5]
q = x**3 - 6*x**2 + 9*x + 1
d1, d2, crit, infl = analyze(q, 0, 5)
qv = {k: q.subs(x, k) for k in [0, 1, 3, 5]}
out.append(("(f) crit 1,3; q(0)=1 q(1)=5 q(3)=1 q(5)=21", crit == [1, 3] and qv == {0: 1, 1: 5, 3: 1, 5: 21}))
out.append(("(f) abs max 21 at 5; abs min 1 at 0 and 3",
            max(qv.values()) == 21 and [k for k in qv if qv[k] == 1] == [0, 3]))
out.append(("(f) rel max 5 at 1; rel min 1 at 3",
            sign_on(d1, 0, 1) > 0 and sign_on(d1, 1, 3) < 0 and sign_on(d1, 3, 5) > 0))

# (g) example -x^2 on (0,3): decreasing, concave down; rate negative and decreasing
h = -x**2
vals = [h.subs(x, k) for k in [0, 1, 2, 3]]
dh = [vals[i+1] - vals[i] for i in range(3)]
out.append(("(g) -x^2: changes -1,-3,-5 (negative, decreasing)", dh == [-1, -3, -5]))

# (h) reservoir depth
Dp = [F(20, 10), F(26, 10), F(36, 10), F(50, 10), F(64, 10), F(74, 10), F(80, 10)]
dd = [Dp[i+1] - Dp[i] for i in range(6)]
out.append(("(h) changes .6 1 1.4 1.4 1 .6", dd == [F(6, 10), F(1), F(14, 10), F(14, 10), F(1), F(6, 10)]))
out.append(("(h) increasing throughout", all(d > 0 for d in dd)))
out.append(("(h) changes rise to t=3 then fall -> inflection near t=3, depth 5.0",
            dd[0] < dd[1] < dd[2] and dd[3] > dd[4] > dd[5] and Dp[3] == 5))

for name, ok in out:
    print(ok, name)
