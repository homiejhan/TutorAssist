"""A2.6.7 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, solve, Eq, S, Rational, E, log, simplify, exp
from math import log10, log as ln, e as E_
x = symbols('x', real=True)
res = []
def close(a, b, tol): return abs(a - b) <= tol
def logsolve(lhs, rhs, args):
    """Solve lhs = rhs via sympy, then keep only candidates for which every argument in `args` is positive."""
    cands = solve(Eq(lhs, rhs), x)
    good = set()
    for c in cands:
        if c.is_real and all(a.subs(x, c) > 0 for a in args):
            good.add(simplify(c))
    return set(simplify(c) for c in cands if c.is_real), good
# Example A
res.append(("A(i) x=7", logsolve(log(2*x - 5, 3), 2, [2*x - 5])[1] == {7}))
res.append(("A(ii) x=e^2 ≈ 7.389", logsolve(5 + 2*log(x), 9, [x])[1] == {E**2} and close(E_**2, 7.389, 5e-4)))
# Example B
allc, good = logsolve(log(x, 2) + log(x - 6, 2), 4, [x, x - 6])
quad = set(solve(Eq(x*(x - 6), 16), x))
res.append(("B candidates {8,-2}, good {8}", quad == {8, -2} and good == {8}))
# Example C
allc, good = logsolve(log(x + 3, 10) - log(x, 10), log(5, 10), [x + 3, x])
res.append(("C(i) x=3/4", good == {Rational(3, 4)} and close(log10(3.75) - log10(0.75), log10(5), 1e-12)))
allc, good = logsolve(log(x**2 - 8), log(2*x), [x**2 - 8, 2*x])
res.append(("C(ii) candidates {4,-2}, good {4}", allc == {4, -2} and good == {4}))
# Example D
# sympy cannot solve the three-log form directly; recompute from the one-to-one step (x-2)(x+2) = 2x-5 and test arguments
cands = set(solve(Eq((x - 2)*(x + 2), 2*x - 5), x))
good = {c for c in cands if all(a.subs(x, c) > 0 for a in [x - 2, x + 2, 2*x - 5])}
res.append(("D candidate {1}, no solution", cands == {1} and good == set()))
res.append(("D domain needs x>2.5 and (x-1)^2>0 there", simplify((x - 2)*(x + 2) - (2*x - 5) - (x - 1)**2) == 0))
# Practice
res.append(("4a x=21", logsolve(log(3*x + 1, 4), 3, [3*x + 1])[1] == {21}))
res.append(("4b x=e^3 ≈ 20.086", logsolve(3*log(x) - 2, 7, [x])[1] == {E**3} and close(E_**3, 20.086, 5e-4)))
allc, good = logsolve(log(x, 3) + log(x + 8, 3), 2, [x, x + 8])
quad = set(solve(Eq(x*(x + 8), 9), x))
res.append(("4c {1}, -9 extraneous", quad == {1, -9} and good == {1}))
allc, good = logsolve(log(x - 1, 2) + log(x + 1, 2), 3, [x - 1, x + 1])
quad = set(solve(Eq((x - 1)*(x + 1), 8), x))
res.append(("4d {3}, -3 extraneous", quad == {3, -3} and good == {3}))
res.append(("4e x=3", logsolve(log(2*x + 1, 10), log(x + 4, 10), [2*x + 1, x + 4])[1] == {3}))
res.append(("4f x=2", logsolve(log(x + 4, 6) - log(x - 1, 6), 1, [x + 4, x - 1])[1] == {2}))
allc, good = logsolve(log(x**2 - 5), log(4*x), [x**2 - 5, 4*x])
res.append(("4g {5}, -1 extraneous", allc == {5, -1} and good == {5}))
I = 10**8.5*10**-12
res.append(("4h I = 10^-3.5 ≈ 3.16e-4; L=85", close(I, 3.16e-4, 5e-7) and close(10*log10(I/1e-12), 85, 1e-9)))
res.append(("CM log(x+15)=1 -> x=-5 valid", solve(Eq(x + 15, 10), x) == [-5]))
# Guidelines/one-to-one property/checking rule verified against Stewart-PC §4.5 (Guidelines for Solving Logarithmic Equations; Examples 7, 10) and Blakely-ACA §11.5 (Properties 1–4; procedure item 2; "check for zeros and negatives").
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
