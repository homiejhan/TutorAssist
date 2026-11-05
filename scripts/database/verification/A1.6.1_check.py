"""A1.6.1 Solving Systems by Graphing — recompute every example and answer-key result."""
from sympy import symbols, Eq, solve, Rational, nsimplify
x, y = symbols("x y")


def sol(e1, e2):
    s = solve([e1, e2], [x, y], dict=True)
    return (s[0][x], s[0][y]) if s else None


def is_solution(pt, eqs):
    return all(e.subs({x: pt[0], y: pt[1]}) for e in eqs)


results = []
# Example A: (2,-1) is a solution, (3,2) is not
A = [Eq(3*x - y, 7), Eq(x + 2*y, 0)]
results.append(("Ex A (2,-1) yes", is_solution((2, -1), A) is True))
results.append(("Ex A (3,2) no", is_solution((3, 2), A) is False))
# Example B
results.append(("Ex B (3,2)", sol(Eq(y, 2*x - 4), Eq(y, -x + 5)) == (3, 2)))
# Example C: rewrite check and solution
results.append(("Ex C rewrite 2", solve(Eq(x - 2*y, 8), y)[0] == Rational(1, 2)*x - 4))
results.append(("Ex C (2,-3)", sol(Eq(2*x + y, 1), Eq(x - 2*y, 8)) == (2, -3)))
# Example D exact (2/3, 7/3) and estimate (0.7, 2.3) within 0.1
sD = sol(Eq(y, 2*x + 1), Eq(y, -x + 3))
results.append(("Ex D exact", sD == (Rational(2, 3), Rational(7, 3))))
results.append(("Ex D estimate", abs(float(sD[0]) - 0.7) < 0.1 and abs(float(sD[1]) - 2.3) < 0.1))
# Practice
results.append(("(a) yes", is_solution((-2, 3), [Eq(x + y, 1), Eq(2*x - y, -7)]) is True))
results.append(("(b) no", is_solution((4, -1), [Eq(3*x + 2*y, 10), Eq(x - y, 3)]) is False))
results.append(("(b) first eq true", bool(Eq(3*x + 2*y, 10).subs({x: 4, y: -1}))))
results.append(("(c) (2,1)", sol(Eq(y, x - 1), Eq(y, -x + 3)) == (2, 1)))
results.append(("(d) (-2,1)", sol(Eq(y, Rational(1, 2)*x + 2), Eq(y, -2*x - 3)) == (-2, 1)))
results.append(("(e) (1,3)", sol(Eq(x + y, 4), Eq(3*x - y, 0)) == (1, 3)))
results.append(("(e) rewrite", solve(Eq(x + y, 4), y)[0] == 4 - x and solve(Eq(3*x - y, 0), y)[0] == 3*x))
results.append(("(f) (-2,2)", sol(Eq(2*x - y, -6), Eq(x + 2*y, 2)) == (-2, 2)))
results.append(("(f) rewrite", solve(Eq(2*x - y, -6), y)[0] == 2*x + 6 and solve(Eq(x + 2*y, 2), y)[0] == 1 - Rational(1, 2)*x))
sg = sol(Eq(y, x + 2), Eq(y, -3*x + 5))
results.append(("(g) exact (0.75,2.75)", sg == (Rational(3, 4), Rational(11, 4))))
results.append(("(g) estimate (0.8,2.8)", abs(float(sg[0]) - 0.8) < 0.1 and abs(float(sg[1]) - 2.8) < 0.1))
results.append(("(g) check -3(0.8)+5=2.6", abs(-3*0.8 + 5 - 2.6) < 1e-9))
results.append(("(h) (3,15)", sol(Eq(y, 2*x + 9), Eq(y, 4*x + 3)) == (3, 15)))
for name, ok in results:
    print(ok, name)
print("ALL", all(ok for _, ok in results))
