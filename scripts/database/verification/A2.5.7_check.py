"""A2.5.7 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, sqrt, solve, Eq, S, real_root, Rational, pi, N, solveset, Reals, root, simplify
x = symbols('x', real=True)
res = []
def cb(t): return real_root(t, 3)
def rsolve(lhs, rhs):
    """real solutions of lhs = rhs with principal (real) roots, by sympy solve + substitution check."""
    sols = solve(Eq(lhs, rhs), x)
    out = set()
    for s in sols:
        try:
            if simplify(lhs.subs(x, s) - rhs.subs(x, s)) == 0 and s.is_real:
                out.add(s)
        except Exception:
            pass
    return out
# Example A
lhs, rhs = sqrt(2*x + 7), x + 2
res.append(("A solution {1}", rsolve(lhs, rhs) == {1}))
res.append(("A -3 extraneous: sqrt(1)=1 vs -1", lhs.subs(x, -3) == 1 and rhs.subs(x, -3) == -1))
res.append(("A squared eq roots -3,1", set(solve(Eq(2*x + 7, (x + 2)**2), x)) == {-3, 1}))
# Example B
res.append(("B x=-4/3", cb(3*Rational(-4, 3) - 4) + 5 == 3 and solve(Eq(3*x - 4, -8), x) == [Rational(-4, 3)]))
# Example C
lhs, rhs = sqrt(x + 7) - sqrt(x - 1), S(2)
res.append(("C solution {2}", rsolve(lhs, rhs) == {2}))
# Example D
res.append(("D(i) x=7", (7 - 3)**Rational(3, 2) == 8 and solve(Eq(x - 3, 8**Rational(2, 3)), x) == [7]))
res.append(("D(ii) x=±8", set(solve(Eq(2*root(x**2, 3) - 8, 0), x)) == {-8, 8} and cb(S(-8))**2 == 4 and cb(S(8))**2 == 4))
# Practice
res.append(("4a {5}", rsolve(sqrt(3*x + 1) - 4, S(0)) == {5}))
res.append(("4b {-13}", cb(2*S(-13) - 1) == -3 and solve(Eq(2*x - 1, -27), x) == [-13]))
res.append(("4c no solution; 10 fails", rsolve(root(x + 6, 4) + 3, S(1)) == set() and root(10 + 6, 4) + 3 == 5))
res.append(("4d {2}, -3 extraneous", rsolve(x + 1, sqrt(x + 7)) == {2} and sqrt(-3 + 7) == 2))
res.append(("4e {5}", rsolve(sqrt(x + 4) + sqrt(x - 1), S(5)) == {5}))
res.append(("4f {4}", (2*4 + 1)**Rational(3, 2) == 27 and solve(Eq(2*x + 1, 27**Rational(2, 3)), x) == [4]))
res.append(("4g {-8,8}", all(3*cb(S(v))**2 - 12 == 0 for v in (-8, 8)) and set(solve(Eq(3*root(x**2, 3) - 12, 0), x)) == {-8, 8}))
L = symbols('L', positive=True)
sol = solve(Eq(3, 2*pi*sqrt(L/S(9.8))), L)
res.append(("4h L = 88.2/(4pi^2) ≈ 2.23", len(sol) == 1 and abs(float(sol[0]) - 88.2/(4*float(pi)**2)) < 1e-9 and abs(float(sol[0]) - 2.23) < 0.005))
res.append(("4h check T(2.234)=3.00", abs(2*float(pi)*(2.234/9.8)**0.5 - 3.00) < 0.005))
# Flow chart / definitions checked against Foerster-AT §8-4 pp. 425–427; n-th Power Property against Blakely-ACA §8.7.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
