from sympy import *
x = symbols('x', real=True)
out = []

# Example A: f' piecewise: -2x-4 on [-3,-1], x-1 on [-1,1], sqrt(4-(x-3)^2) on [1,5]
p1, p2, p3 = -2*x - 4, x - 1, sqrt(4 - (x - 3)**2)
out.append(("A continuity", p1.subs(x, -1) == p2.subs(x, -1) == -2 and p2.subs(x, 1) == 0 == p3.subs(x, 1) and p1.subs(x, -3) == 2))
fpA = lambda v: float(p1.subs(x, v)) if v <= -1 else (float(p2.subs(x, v)) if v <= 1 else float(p3.subs(x, v)))
out.append(("A zeros", fpA(-2) == 0 and fpA(1) == 0 and abs(fpA(5)) < 1e-12))
out.append(("A signs", fpA(-2.5) > 0 and fpA(-1.5) < 0 and fpA(0) < 0 and fpA(2) > 0 and fpA(4.9) > 0))
out.append(("A monotonic f'", fpA(-3) > fpA(-2) > fpA(-1) and fpA(-1) < fpA(0) < fpA(1) < fpA(2) < fpA(3) and fpA(3) > fpA(4) > fpA(5)))
out.append(("A f''(0)=1, f'(3)=2", diff(p2, x) == 1 and p3.subs(x, 3) == 2))
# Example B: f = x^3/3 - x, f' = x^2 - 1, f'' = 2x
f = x**3/3 - x
out.append(("B", expand(diff(f, x) - (x**2 - 1)) == 0 and diff(f, x, 2) == 2*x))
# uniqueness: check other assignments fail (I=x^2-1, II=2x, III=x^3/3-x)
G = {'I': x**2 - 1, 'II': 2*x, 'III': x**3/3 - x}
import itertools
good = [perm for perm in itertools.permutations(G) if simplify(diff(G[perm[0]], x) - G[perm[1]]) == 0 and simplify(diff(G[perm[1]], x) - G[perm[2]]) == 0]
out.append(("B unique", good == [('III', 'I', 'II')]))
# Example C
fp = {0: 3, 1: 1, 2: -2, 3: -1, 4: 2}
out.append(("C IVT", fp[1] > 0 > fp[2]))
out.append(("C MVT", Rational(fp[4] - fp[2], 2) == 2))
# Example D
f2 = (x**2 - 4)/2
out.append(("D", solveset(f2, x, Reals) == FiniteSet(-2, 2) and f2.subs(x, -2.5) > 0 and f2.subs(x, 0) < 0 and f2.subs(x, 2.5) > 0))
# Practice graph: x+1 on [-2,0], 1-x on [0,3], 2x-8 on [3,5]
q1, q2, q3 = x + 1, 1 - x, 2*x - 8
out.append(("prac continuity", q1.subs(x, 0) == q2.subs(x, 0) == 1 and q2.subs(x, 3) == q3.subs(x, 3) == -2 and q3.subs(x, 5) == 2 and q1.subs(x, -2) == -1))
fpP = lambda v: (q1 if v <= 0 else q2 if v <= 3 else q3).subs(x, v)
out.append(("a", fpP(-1) == 0 and fpP(1) == 0 and fpP(4) == 0 and fpP(-1.5) < 0 and fpP(0) > 0 and fpP(2) < 0 and fpP(4.5) > 0))
out.append(("b", (fpP(0.9) > 0 and fpP(1.1) < 0) and (fpP(-1.1) < 0 and fpP(-0.9) > 0) and (fpP(3.9) < 0 and fpP(4.1) > 0)))
out.append(("c,d", diff(q1, x) > 0 and diff(q2, x) < 0 and diff(q3, x) > 0))
out.append(("e", diff(q2, x) == -1 and diff(q3, x) == 2))
out.append(("f", (-4 < 0 < 2) and Rational(5 - 2, 5 - 3) == Rational(3, 2)))
g2 = (x + 1)*(x - 2)**2/2
out.append(("g", g2.subs(x, -1.5) < 0 and g2.subs(x, 0) > 0 and g2.subs(x, 2.5) > 0 and g2.subs(x, -2) == -8 and g2.subs(x, 3) == 2))
H = {'I': 3*x**2 - 4, 'II': x**4/4 - 2*x**2, 'III': x**3 - 4*x}
good = [perm for perm in itertools.permutations(H) if simplify(diff(H[perm[0]], x) - H[perm[1]]) == 0 and simplify(diff(H[perm[1]], x) - H[perm[2]]) == 0]
out.append(("h unique", good == [('II', 'III', 'I')]))
out.append(("h zeros", solveset(H['I'], x, Reals) == FiniteSet(-2/sqrt(3), 2/sqrt(3)) and solveset(H['III'], x, Reals) == FiniteSet(-2, 0, 2)))
for n, v in out:
    print(v, n)
