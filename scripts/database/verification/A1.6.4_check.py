"""A1.6.4 Solving Special Systems — recompute every example and answer-key result."""
from sympy import symbols, Eq, solve, Rational, simplify, linsolve, S, EmptySet
x, y, k = symbols("x y k")


def classify(e1, e2):
    """Return 'one' | 'none' | 'inf' from the equations themselves (sympy linsolve)."""
    res = linsolve([e1, e2], x, y)
    if res == EmptySet:
        return "none"
    (sx, sy), = res
    return "inf" if (sx.free_symbols or sy.free_symbols) else "one"


def si(eq):
    """slope-intercept (m, b) of a linear equation in x, y"""
    ex = solve(eq, y)[0]
    return ex.coeff(x, 1), ex.coeff(x, 0)


R = []
# Example A
A1, A2 = Eq(y, 3*x - 2), Eq(-3*x + y, 4)
R.append(("Ex A none", classify(A1, A2) == "none"))
R.append(("Ex A slopes/intercepts (3,-2),(3,4)", (si(A1), si(A2)) == ((3, -2), (3, 4))))
R.append(("Ex A substitution -2=4", simplify((-3*x + (3*x - 2)) - 4) == -6))  # -2 - 4 = -6 ≠ 0, false
R.append(("Ex A (1,1) on line1 not line2", A1.subs({x: 1, y: 1}) == True and bool(A2.subs({x: 1, y: 1})) is False))
# Example B
B1, B2 = Eq(y, -x + 3), Eq(2*x + 2*y, 6)
R.append(("Ex B inf", classify(B1, B2) == "inf"))
R.append(("Ex B same si", si(B1) == si(B2) == (-1, 3)))
R.append(("Ex B 0=0", simplify((-2*(x + y) + (2*x + 2*y)) - (-6 + 6)) == 0))
R.append(("Ex B checks", bool(B2.subs({x: 0, y: 3})) and bool(B2.subs({x: 5, y: -2}))))
# Example C
R.append(("Ex C(i) none", classify(Eq(3*y, 2*x - 6), Eq(-2*x + 3*y, 6)) == "none"))
R.append(("Ex C(i) si", (si(Eq(3*y, 2*x - 6)), si(Eq(-2*x + 3*y, 6))) == ((Rational(2, 3), -2), (Rational(2, 3), 2))))
R.append(("Ex C(ii) inf", classify(Eq(y, 4*(x - 1)), Eq(4*x - y, 4)) == "inf"))
R.append(("Ex C(iii) one (0,1)", classify(Eq(y, 2*x + 1), Eq(y, -x + 1)) == "one" and solve([Eq(y, 2*x + 1), Eq(y, -x + 1)], [x, y]) == {x: 0, y: 1}))
# Example D
R.append(("Ex D none", classify(Eq(y, 25*x + 150), Eq(y, 25*x + 90)) == "none"))
R.append(("Ex D diff 60", 150 - 90 == 60))
# Practice
R.append(("(a) none; 3=-5 false", classify(Eq(y, 2*x + 3), Eq(y, 2*x - 5)) == "none" and 3 != -5))
R.append(("(b) inf; both y=x-4", classify(Eq(x - y, 4), Eq(2*x - 2*y, 8)) == "inf" and si(Eq(x - y, 4)) == si(Eq(2*x - 2*y, 8)) == (1, -4)))
R.append(("(c) none", classify(Eq(y, -3*x + 1), Eq(3*x + y, 7)) == "none" and si(Eq(3*x + y, 7)) == (-3, 7)))
R.append(("(d) inf", classify(Eq(2*x + y, 6), Eq(y, -2*(x - 3))) == "inf" and si(Eq(2*x + y, 6)) == (-2, 6)))
e1, e2 = Eq(y, Rational(1, 2)*x - 1), Eq(x - 3*y, 3)
R.append(("(e) one at (0,-1)", classify(e1, e2) == "one" and solve([e1, e2], [x, y]) == {x: 0, y: -1} and si(e2) == (Rational(1, 3), -1)))
# (f) conceptual: false statement -> inconsistent, parallel — checked against Holt §5-4 p. 352 Method 3 and p. 353 table
R.append(("(f) 0=7 false", 0 != 7))
# (g) k = 2: second line y = 2x - 5; no solution iff slopes equal and intercepts differ
R.append(("(g) second si (2,-5)", si(Eq(4*x - 2*y, 10)) == (2, -5)))
R.append(("(g) k=2 none", classify(Eq(y, 2*x + 2), Eq(4*x - 2*y, 10)) == "none"))
R.append(("(g) k=3 one", classify(Eq(y, 3*x + 2), Eq(4*x - 2*y, 10)) == "one"))
# (h)
R.append(("(h) never at 15", classify(Eq(y, 15*x + 120), Eq(y, 15*x + 45)) == "none"))
R.append(("(h) 15 weeks 345", solve([Eq(y, 15*x + 120), Eq(y, 20*x + 45)], [x, y]) == {x: 15, y: 345}))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
