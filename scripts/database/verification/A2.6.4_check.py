"""A2.6.4 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, log, S, Rational, E, simplify, solve, Eq, solveset, Reals, Interval, oo, exp
from math import e, log as ln, log10
x = symbols('x', real=True)
res = []
def lg(v, b): return simplify(log(S(v), S(b)))
def close(a, b, tol): return abs(a - b) <= tol
# Example A
res.append(("A 3^x points", [S(3)**t for t in (-1, 0, 1)] == [Rational(1, 3), 1, 3]))
res.append(("A log_3 points", lg(Rational(1, 3), 3) == -1 and lg(1, 3) == 0 and lg(3, 3) == 1 and lg(9, 3) == 2))
# Example B
f = lambda t: lg(t - 3, 2) + 1
res.append(("B points (4,1),(5,2),(7,3),(3.5,0)", f(S(4)) == 1 and f(S(5)) == 2 and f(S(7)) == 3 and f(Rational(7, 2)) == 0))
res.append(("B domain x>3", solveset(x - 3 > 0, x, Reals) == Interval.open(3, oo)))
res.append(("B x-int from definition", solve(Eq(x - 3, S(2)**-1), x) == [Rational(7, 2)]))
# Example C
g = lambda t: -ln(t + 2)
res.append(("C (-1,0); (e-2,-1); (1/e-2,1)", g(-1) == 0 and close(g(e - 2), -1, 1e-12) and close(g(1/e - 2), 1, 1e-12)))
# Ex C picture: window x -3..6, y -3..4 shows the asymptote x = -2, the three plotted points (decimals to 3 places) and the curve's fall to -ln 8 at x = 6
res.append(("C graph", close(e - 2, 0.718, 5e-4) and close(1/e - 2, -1.632, 5e-4) and close(g(0.718), -1, 1e-3) and close(g(-1.632), 1, 1e-3)
            and -3 < -2 < 6 and -3 <= g(6) <= 4 and close(g(-2 + exp(-4).evalf()), 4, 1e-9)))
res.append(("C e-2≈0.72, 1/e-2≈-1.63, -ln7≈-1.95", close(e - 2, 0.72, 0.005) and close(1/e - 2, -1.63, 0.005) and close(-ln(7), -1.95, 0.005)))
# Example D
res.append(("D(i) domains", solveset(2*x - 6 > 0, x, Reals) == Interval.open(3, oo) and solveset(4 - x > 0, x, Reals) == Interval.open(-oo, 4)))
res.append(("D(ii) log_3(x+2) through (-1,0),(1,1),(7,2)", lg(-1 + 2, 3) == 0 and lg(1 + 2, 3) == 1 and lg(7 + 2, 3) == 2))
# Practice
res.append(("4a 4^x table", [S(4)**t for t in (-1, 0, 1, 2)] == [Rational(1, 4), 1, 4, 16]))
res.append(("4a log_4 swapped", lg(Rational(1, 4), 4) == -1 and lg(1, 4) == 0 and lg(4, 4) == 1 and lg(16, 4) == 2))
res.append(("4b points", lg(-3 + 4, 2) == 0 and lg(-2 + 4, 2) == 1 and lg(0 + 4, 2) == 2))
res.append(("4c points, x-int 9", lg(1, 3) - 2 == -2 and lg(3, 3) - 2 == -1 and lg(9, 3) - 2 == 0))
res.append(("4d points", -log10(2 - 1) == 0 and close(-log10(11 - 1), -1, 1e-12) and close(-log10(1.1 - 1), 1, 1e-9)))
res.append(("4e points", ln(3 - 2) == 0 and close(ln(3 - (3 - e)), 1, 1e-12) and close(3 - e, 0.28, 0.005) and close(3 - 1/e, 2.63, 0.005)))
res.append(("4f domains", solveset(5*x - 10 > 0, x, Reals) == Interval.open(2, oo) and solveset(x**2 + 1 > 0, x, Reals) == Reals and solveset(1 - 2*x > 0, x, Reals) == Interval.open(-oo, Rational(1, 2))))
b = symbols('b', positive=True)
res.append(("4g b=4", solve(Eq(log(4)/log(b), 1), b) == [4] and lg(6 - 2, 4) == 1))
y = symbols('y', real=True)
inv = solve(Eq(x, E**y - 1), y)
res.append(("4h f^-1 = ln(x+1)", len(inv) == 1 and simplify(inv[0] - log(x + 1)) == 0))
res.append(("4h f(1)=e-1≈1.718, ln(2.718)≈1", close(e - 1, 1.718, 5e-4) and close(ln(2.718), 1, 5e-4)))
# Table of features (domain/range/intercept/asymptote/inverse by construction) checked against Blakely-ACA §11.3 "Summary of the graph of y = log_a x" and Larson-PWL §3.2 p. 44; mirror-image statement against Foerster-AT §6-12 p. 290.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
