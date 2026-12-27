"""PC.2.6 checks: each model rebuilt from the verbal description, then optimized with calculus
(an independent check of the graphical optimum the lesson reports)."""
import sympy as sp

x, p, r, w, n = sp.symbols('x p r w n', positive=True)

def opt(f, v, lo, hi):
    c = [s for s in sp.solve(sp.diff(f, v), v) if s.is_real and lo < s < hi]
    return c

def close(a, b, tol=0.01):
    return abs(float(a) - float(b)) < tol

out = []
# Example A: 400 tickets at $12, each $0.50 increase loses 10 tickets
N = 400 - 10*(p - 12)/sp.Rational(1, 2)
out.append(("A N(p) = 640 - 20p", sp.expand(N) == 640 - 20*p))
R = sp.expand(p*N)
out.append(("A R(p) = -20p^2 + 640p", R == -20*p**2 + 640*p))
out.append(("A domain: N >= 0 -> p <= 32", sp.solve(sp.Eq(N, 0), p) == [32]))
c = opt(R, p, 0, 32)
out.append(("A max at p = 16, R = 5120, N = 320", c == [16] and R.subs(p, 16) == 5120 and N.subs(p, 16) == 320))
out.append(("A check N(12) = 400, N(12.5) = 390", N.subs(p, 12) == 400 and N.subs(p, sp.Rational(25, 2)) == 390))
# Example B: road side costs $8/ft, other three sides $4/ft, budget $2400; x = side along road, y = depth
y = (2400 - 12*x)/8
out.append(("B cost 8x + 4x + 4(2y) = 2400 -> y = 300 - 1.5x", sp.expand(y) == 300 - sp.Rational(3, 2)*x
            and sp.simplify(8*x + 4*x + 8*y - 2400) == 0))
A = sp.expand(x*y)
out.append(("B A(x) = 300x - 1.5x^2", A == 300*x - sp.Rational(3, 2)*x**2))
out.append(("B domain 0 < x < 200", sp.solve(sp.Eq(y, 0), x) == [200]))
c = opt(A, x, 0, 200)
out.append(("B max at x = 100, y = 150, A = 15000", c == [100] and y.subs(x, 100) == 150 and A.subs(x, 100) == 15000))
out.append(("B cost check 12(100) + 8(150) = 2400", 12*100 + 8*150 == 2400))
# Example C: open box, square base x, volume 32: h = 32/x^2, S = x^2 + 4xh
h = 32/x**2
S = x**2 + 4*x*h
out.append(("C S(x) = x^2 + 128/x", sp.simplify(S - (x**2 + 128/x)) == 0))
c = opt(S, x, 0, sp.oo)
out.append(("C min at x = 4, h = 2, S = 48", c == [4] and h.subs(x, 4) == 2 and S.subs(x, 4) == 48))
out.append(("C check S(2) = 68, S(6) = 57.33", S.subs(x, 2) == 68 and close(S.subs(x, 6), 57.333)))
out.append(("C volume check 4*4*2 = 32", 4*4*2 == 32))

# Practice
C = 40 + 28*x
out.append(("(a) C(m)=40+28m; C(12)=376; average (40+28m)/m -> 31.33 at 12", C.subs(x, 12) == 376 and close((C/x).subs(x, 12), 31.333)))
out.append(("(a) average cost -> 28 as m grows", sp.limit(C/x, x, sp.oo) == 28))
Nb = 300 - 15*(p - 4)/sp.Rational(1, 4)
Rb = sp.expand(p*Nb)
out.append(("(b) N = 540 - 60p, R = -60p^2 + 540p", sp.expand(Nb) == 540 - 60*p and Rb == -60*p**2 + 540*p))
out.append(("(b) domain 0 <= p <= 9; max p=4.5, R=1215, N=270", sp.solve(sp.Eq(Nb, 0), p) == [9] and opt(Rb, p, 0, 9) == [sp.Rational(9, 2)]
            and Rb.subs(p, sp.Rational(9, 2)) == 1215 and Nb.subs(p, sp.Rational(9, 2)) == 270))
V = x*(16 - 2*x)*(10 - 2*x)
out.append(("(c) V = x(16-2x)(10-2x), domain (0,5), max x=2, V=144", opt(V, x, 0, 5) == [2] and V.subs(x, 2) == 144))
Ad = 2*x*(12 - x**2)
out.append(("(d) A = 2x(12-x^2), domain (0, sqrt12), max x=2, A=32", opt(Ad, x, 0, sp.sqrt(12)) == [2] and Ad.subs(x, 2) == 32))
Sc = 2*sp.pi*r**2 + 1000/r
c = opt(Sc, r, 0, sp.oo)
out.append(("(e) h = 500/(pi r^2), S = 2 pi r^2 + 1000/r", sp.simplify(2*sp.pi*r**2 + 2*sp.pi*r*(500/(sp.pi*r**2)) - Sc) == 0))
out.append(("(e) min r ~ 4.30, S ~ 348.7, h ~ 8.60", len(c) == 1 and close(c[0], 4.301) and close(Sc.subs(r, c[0]), 348.73, 0.05)
            and close(500/(sp.pi*c[0]**2), 8.60)))
xx = sp.symbols('xx', nonnegative=True)
d2 = (xx - 3)**2 + xx
out.append(("(f) d^2 = x^2 - 5x + 9; min x = 2.5, d = sqrt(2.75) ~ 1.66", sp.expand(d2) == xx**2 - 5*xx + 9
            and sp.solve(sp.diff(d2, xx), xx) == [sp.Rational(5, 2)] and close(sp.sqrt(d2.subs(xx, sp.Rational(5, 2))), 1.658)))
out.append(("(f) closest point (2.5, 1.58)", close(sp.sqrt(sp.Rational(5, 2)), 1.581)))
P = 2*w + 100/w
c = opt(P, w, 0, sp.oo)
out.append(("(g) P = 2w + 100/w; min w = sqrt50 ~ 7.07, P ~ 28.28 (a square)", c == [5*sp.sqrt(2)] and close(P.subs(w, c[0]), 28.284)
            and close(50/c[0], c[0], 1e-9)))
Y = sp.expand((30 + n)*(400 - 10*n))
out.append(("(h) Y = -10n^2 + 100n + 12000; domain 0<=n<=40; max n=5, Y=12250", Y == -10*n**2 + 100*n + 12000
            and opt(Y, n, 0, 40) == [5] and Y.subs(n, 5) == 12250))
out.append(("(h) Y(0) = 12000", Y.subs(n, 0) == 12000))

for name, ok in out:
    print(ok, name)
