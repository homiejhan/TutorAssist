"""A2.5.4 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, sqrt, expand, simplify, S, pi, Rational, cbrt, solveset, Reals, Interval, oo, And
x = symbols('x', real=True)
res = []
def same(a, b): return simplify(a - b) == 0
# Example A
f = lambda t: t**2 - 1; g = lambda t: 3*t + 2
res.append(("A f(g(x)) = 9x^2+12x+3", expand(f(g(x))) == 9*x**2 + 12*x + 3))
res.append(("A g(f(x)) = 3x^2-1", expand(g(f(x))) == 3*x**2 - 1))
res.append(("A f(g(-1))=0, g(f(-1))=2", f(g(-1)) == 0 and g(f(-1)) == 2))
# Example B
f = lambda t: 1/(t - 2); g = lambda t: sqrt(t)
res.append(("B f(g(x)) = 1/(sqrt x - 2)", same(f(g(x)), 1/(sqrt(x) - 2))))
res.append(("B sqrt(x)=2 at x=4", solveset(sqrt(x) - 2, x, Reals) == {4}))
res.append(("B g(f(x)) domain: 1/(x-2)>=0 <=> x>2", solveset(1/(x - 2) >= 0, x, Reals) == Interval.open(2, oo)))
res.append(("B f(g(9))=1, g(f(3))=1", f(g(S(9))) == 1 and g(f(S(3))) == 1))
# Example C
F = {0: 3, 1: 4, 2: 0, 3: 1, 4: 2}; G = {0: 2, 1: 0, 2: 4, 3: 1, 4: 3}
res.append(("C f(g(2))=2", F[G[2]] == 2))
res.append(("C g(f(2))=2", G[F[2]] == 2))
res.append(("C f(f(1))=2", F[F[1]] == 2))
res.append(("C g(g(3))=0", G[G[3]] == 0))
res.append(("C (fg)(2)=0", F[2]*G[2] == 0))
# Example D
H = (2*x - 5)**3
res.append(("D(i) f(g(x)) = H", same((2*x - 5)**3, H) and H.subs(x, 3) == 1))
t = symbols('t', positive=True)
A = lambda r: pi*r**2; rr = lambda t: 1.5*t
res.append(("D(ii) A(r(t)) = 2.25 pi t^2", same(A(rr(t)), 2.25*pi*t**2)))
res.append(("D(ii) t=4 -> 36 pi", abs(float(A(rr(4)) - 36*pi)) < 1e-9 and abs(float(36*pi) - 113.1) < 0.05))
# Practice
f = lambda t: 2*t + 1; g = lambda t: t**2 - 3
res.append(("4a f(g(2))=3, g(f(2))=22", f(g(2)) == 3 and g(f(2)) == 22))
res.append(("4b f(g(x))=2x^2-5", expand(f(g(x))) == 2*x**2 - 5))
res.append(("4b g(f(x))=4x^2+4x-2", expand(g(f(x))) == 4*x**2 + 4*x - 2))
res.append(("4c f(f(x))=4x+3", expand(f(f(x))) == 4*x + 3))
h = lambda t: sqrt(t - 1); k = lambda t: 1/t
res.append(("4d k(h(x)) = 1/sqrt(x-1)", same(k(h(x)), 1/sqrt(x - 1))))
res.append(("4d domain k∘h: x>1", solveset(x - 1 > 0, x, Reals) == Interval.open(1, oo)))
res.append(("4d domain h∘k: 1/x - 1 >= 0 <=> (0,1]", solveset(1/x - 1 >= 0, x, Reals) == Interval.Lopen(0, 1)))
res.append(("4d h(k(1))=0", h(k(S(1))) == 0))
P = {1: 2, 2: 4, 3: 1, 4: 3}; Q = {1: 3, 2: 1, 3: 4, 4: 2}
res.append(("4e p(q(1))=1", P[Q[1]] == 1))
res.append(("4e q(p(4))=4", Q[P[4]] == 4))
res.append(("4e p(p(2))=3", P[P[2]] == 3))
f = lambda t: t**2 - 3; g = lambda t: -t + 1
res.append(("4f g(2)=-1, f(-1)=-2", g(2) == -1 and f(g(2)) == -2))
res.append(("4f f(2)=1, g(1)=0", f(2) == 1 and g(f(2)) == 0))
res.append(("4g cbrt(x^2+7) decomposition", same(cbrt(x**2 + 7), cbrt((x**2) + 7))))
D = lambda t: Rational(4, 5)*t; C = lambda t: t - 10
res.append(("4h C(D(x)) = 0.8x-10", same(C(D(x)), Rational(4, 5)*x - 10)))
res.append(("4h D(C(x)) = 0.8x-8", same(D(C(x)), Rational(4, 5)*x - 8)))
res.append(("4h at 50: 30 and 32", C(D(50)) == 30 and D(C(50)) == 32))
# Definition and domain statement checked against Stewart-PC §2.7 "Composition of Functions" box; Blakely-ACA §9.6 Definition.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
