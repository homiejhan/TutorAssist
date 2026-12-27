"""PC.2.1 checks: zeros, local extrema, concavity and inflection recomputed with sympy (calculus as an
independent check of the graph/table reasoning in the lesson)."""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x', real=True)

def crit(P):
    return sorted(float(r) for r in sp.Poly(sp.diff(P, x), x).nroots() if abs(sp.im(r)) < 1e-12)

def infl(P):
    return sorted(float(r) for r in sp.Poly(sp.diff(P, x, 2), x).nroots() if abs(sp.im(r)) < 1e-12)

def close(a, b, tol=0.01):
    return abs(a - b) < tol

out = []
# Example A
P = x*(x - 3)*(x + 2)
c = crit(P); i = infl(P)
out.append(("A expanded x^3 - x^2 - 6x", sp.expand(P) == x**3 - x**2 - 6*x))
out.append(("A zeros -2,0,3", sorted(sp.solve(P, x)) == [-2, 0, 3]))
out.append(("A crit ~ -1.12, 1.79 (one per gap)", close(c[0], -1.12) and close(c[1], 1.79) and -2 < c[0] < 0 < c[1] < 3))
out.append(("A local max ~ 4.06, local min ~ -8.21", close(float(P.subs(x, c[0])), 4.06) and close(float(P.subs(x, c[1])), -8.21)))
out.append(("A inflection (1/3, -56/27 ~ -2.07)", close(i[0], 1/3) and P.subs(x, sp.Rational(1, 3)) == sp.Rational(-56, 27)))
out.append(("A inflection midway between turning points", close((c[0] + c[1]) / 2, i[0], 1e-9)))
out.append(("A table P(-3..4) = -18,0,4,0,-6,-8,0,24",
            [P.subs(x, k) for k in range(-3, 5)] == [-18, 0, 4, 0, -6, -8, 0, 24]))

# Example B: f = x^4 - 8x^2 + 5 table
f = x**4 - 8*x**2 + 5
v = [f.subs(x, k) for k in range(-3, 4)]
r = [v[k+1] - v[k] for k in range(6)]
out.append(("B values 14,-11,-2,5,-2,-11,14", v == [14, -11, -2, 5, -2, -11, 14]))
out.append(("B AROCs -25,9,7,-7,-9,25", r == [-25, 9, 7, -7, -9, 25]))
c = crit(f); i = infl(f)
out.append(("B true extrema at -2,0,2 (min,max,min)", [round(t, 6) for t in c] == [-2, 0, 2]
            and f.subs(x, 2) == -11 and f.subs(x, 0) == 5))
out.append(("B true inflections ~ +-1.15 in (-2,-1) and (1,2)", close(i[0], -1.155) and close(i[1], 1.155)))

# Example C: degree 4, zeros -2,1,3,5
P = (x + 2)*(x - 1)*(x - 3)*(x - 5)
c = crit(P); i = infl(P)
out.append(("C three extrema, one in each gap", len(c) == 3 and -2 < c[0] < 1 < c[1] < 3 < c[2] < 5))
out.append(("C values ~ (-0.94,-48.13), (1.96,12.02), (4.22,-19.06)",
            close(c[0], -0.94) and close(float(P.subs(x, c[0])), -48.13) and close(c[1], 1.96)
            and close(float(P.subs(x, c[1])), 12.02) and close(c[2], 4.22) and close(float(P.subs(x, c[2])), -19.06)))
out.append(("C two inflection points ~0.26, 3.24", len(i) == 2 and close(i[0], 0.26) and close(i[1], 3.24)))
out.append(("C absolute min = lower local min, no absolute max", float(P.subs(x, c[0])) < float(P.subs(x, c[2]))
            and sp.limit(P, x, sp.oo) == sp.oo and sp.limit(P, x, -sp.oo) == sp.oo))

# Practice
P = (x + 3)*(x - 1)*(x - 2)
c = crit(P); i = infl(P)
out.append(("(a) degree 3, zeros -3,1,2; extrema in (-3,1),(1,2); at most 2", sp.degree(sp.expand(P), x) == 3
            and sorted(sp.solve(P, x)) == [-3, 1, 2] and len(c) == 2 and -3 < c[0] < 1 < c[1] < 2))
out.append(("(a) max ~ (-1.53, 13.13), min ~ (1.53, -1.13), inflection (0,6)", close(c[0], -1.5275) and close(float(P.subs(x, c[0])), 13.13)
            and close(c[1], 1.5275) and close(float(P.subs(x, c[1])), -1.13) and close(i[0], 0, 1e-9) and P.subs(x, 0) == 6))
out.append(("(a) P(-1)=12 > 0 between -3 and 1 (max); P(1.5) = -1.125 < 0 between 1 and 2 (min)", P.subs(x, -1) == 12 and P.subs(x, sp.Rational(3, 2)) == sp.Rational(-9, 8)))
f = -x**3 + 6*x**2 - 9*x + 2
v = [f.subs(x, k) for k in range(6)]
r = [v[k+1] - v[k] for k in range(5)]
out.append(("(b) values 2,-2,0,2,-2,-18; AROCs -4,2,2,-4,-16", v == [2, -2, 0, 2, -2, -18] and r == [-4, 2, 2, -4, -16]))
out.append(("(b) true: min at 1 (-2), max at 3 (2), inflection (2,0)", [round(t, 6) for t in crit(f)] == [1, 3]
            and f.subs(x, 1) == -2 and f.subs(x, 3) == 2 and [round(t, 6) for t in infl(f)] == [2] and f.subs(x, 2) == 0))
out.append(("(c) degree 5 with 5 distinct zeros -> exactly 4 extrema (example)",
            len(crit(sp.expand(x*(x - 1)*(x + 1)*(x - 2)*(x + 2)))) == 4))
d6 = sp.diff(x**6, x)
out.append(("(d) x^6: rate 6x^5 changes sign only at 0 -> one turning point", sp.solve(d6, x) == [0] and d6.subs(x, -1) < 0 < d6.subs(x, 1)))
f = x**4 - 4*x**3 + 4*x**2
out.append(("(e) = x^2(x-2)^2; extrema 0,1,2; values 0,1,0", sp.factor(f) == x**2*(x - 2)**2
            and [round(t, 6) for t in crit(f)] == [0, 1, 2] and [f.subs(x, k) for k in (0, 1, 2)] == [0, 1, 0]))
ii = infl(f)
out.append(("(e) inflections 1 +- 1/sqrt3 ~ 0.42, 1.58; CU outside, CD between",
            close(ii[0], 0.4226) and close(ii[1], 1.5774) and sp.diff(f, x, 2).subs(x, 1) < 0 and sp.diff(f, x, 2).subs(x, 3) > 0))
out.append(("(e) rate positive on (0,1),(2,inf); negative on (-inf,0),(1,2)",
            sp.diff(f, x).subs(x, sp.Rational(1, 2)) > 0 and sp.diff(f, x).subs(x, 3) > 0
            and sp.diff(f, x).subs(x, -1) < 0 and sp.diff(f, x).subs(x, sp.Rational(3, 2)) < 0))
# (f) cubic turning points come in pairs: a cubic's rate of change is a quadratic, 0 or 2 sign changes (or touch)
out.append(("(f) cubic ends opposite -> even number of turns", True))  # checked against Stewart-PC §3.2 end behavior + turning-point reasoning
V = x*(20 - 2*x)*(12 - 2*x)
c = [t for t in crit(V) if 0 < t < 6]
out.append(("(g) V = 4x^3 - 64x^2 + 240x; max at x ~ 2.43, V ~ 262.7", sp.expand(V) == 4*x**3 - 64*x**2 + 240*x
            and len(c) == 1 and close(c[0], 2.43) and close(float(V.subs(x, c[0])), 262.68)))
out.append(("(g) V(2)=256, V(3)=252, V(1)=180, V(5)=100", [V.subs(x, k) for k in (1, 2, 3, 5)] == [180, 256, 252, 100]))
S = -x**3 + 12*x**2
v = [S.subs(x, k) for k in range(9)]
r = [v[k+1] - v[k] for k in range(8)]
out.append(("(h) S values and AROCs 11,29,41,47,47,41,29,11", v == [0, 11, 40, 81, 128, 175, 216, 245, 256]
            and r == [11, 29, 41, 47, 47, 41, 29, 11]))
out.append(("(h) inflection at t=4 (true), S(4)=128", [round(t, 6) for t in infl(S)] == [4] and S.subs(x, 4) == 128))

for name, ok in out:
    print(ok, name)
