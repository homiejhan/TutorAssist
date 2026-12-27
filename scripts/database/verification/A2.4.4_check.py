"""A2.4.4 — recompute remainders, factor tests and factorizations from the statements."""
from sympy import symbols, Poly, div, expand, factor_list, I, simplify, solve

x = symbols("x")

def synth(coeffs, c):
    row = [coeffs[0]]
    for a in coeffs[1:]:
        row.append(row[-1] * c + a)
    return row[:-1], row[-1]

def rem(P, c):
    return div(Poly(P, x), Poly(x - c, x))[1].as_expr()

def fact_ok(P, claimed):
    return expand(P - claimed) == 0 and sum(e for f, e in factor_list(claimed)[1]) == sum(e for f, e in factor_list(P)[1])

PA = x**4 - 3 * x**3 + 2 * x - 5
PB = 2 * x**3 + 5 * x**2 - 4 * x - 3
PC = x**3 - 7 * x**2 + 4 * x + 12
PD = x**4 - 2 * x**3 - 2 * x**2 - 2 * x - 3

checks = {
    "A P(2)=-9 = remainder": PA.subs(x, 2) == -9 and rem(PA, 2) == -9,
    "A table": synth([1, -3, 0, 2, -5], 2) == ([1, -1, -2, -2], -9),
    "A identity": expand((x - 2) * (x**3 - x**2 - 2 * x - 2) - 9 - PA) == 0,
    "B P(-3)=0": PB.subs(x, -3) == 0 and (-54 + 45 + 12 - 3) == 0,
    "B P(1)=0": PB.subs(x, 1) == 0,
    "B factorization": fact_ok(PB, (x + 3) * (x - 1) * (2 * x + 1)),
    "C P(2)=0": PC.subs(x, 2) == 0,
    "C row": synth([1, -7, 4, 12], 2) == ([1, -5, -6], 0),
    "C factorization": fact_ok(PC, (x - 2) * (x - 6) * (x + 1)),
    "C checks": PC.subs(x, 6) == 0 and PC.subs(x, -1) == 0,
    "D row1": synth([1, -2, -2, -2, -3], -1) == ([1, -3, 1, -3], 0),
    "D row2": synth([1, -3, 1, -3], 3) == ([1, 0, 1], 0),
    "D factorization": fact_ok(PD, (x + 1) * (x - 3) * (x**2 + 1)),
    "D zeros": set(solve(PD, x)) == {-1, 3, I, -I},
    # practice
    "(a)": (x**3 - 4 * x**2 + 6 * x - 1).subs(x, 3) == 8 and synth([1, -4, 6, -1], 3) == ([1, -1, 3], 8),
    "(b)": (2 * x**4 + x**2 - 5).subs(x, -1) == -2 and synth([2, 0, 1, 0, -5], -1) == ([2, -2, 3, -3], -2),
    "(c)": (x**3 + 2 * x**2 - 5 * x - 6).subs(x, 2) == 0 and (x**3 + 2 * x**2 - 5 * x - 6).subs(x, 1) == -8
           and synth([1, 2, -5, -6], 2) == ([1, 4, 3], 0) and synth([1, 2, -5, -6], 1) == ([1, 3, -2], -8),
    "(d)": synth([1, -2, -11, 12], 4) == ([1, 2, -3], 0) and fact_ok(x**3 - 2 * x**2 - 11 * x + 12, (x - 4) * (x + 3) * (x - 1)),
    "(e)": synth([2, 1, -5, 2], -2) == ([2, -3, 1], 0) and fact_ok(2 * x**3 + x**2 - 5 * x + 2, (x + 2) * (2 * x - 1) * (x - 1)),
    "(f)": synth([1, -3, 7, -5], 1) == ([1, -2, 5], 0) and fact_ok(x**3 - 3 * x**2 + 7 * x - 5, (x - 1) * (x**2 - 2 * x + 5))
           and set(solve(x**3 - 3 * x**2 + 7 * x - 5, x)) == {1, 1 + 2 * I, 1 - 2 * I},
    "(f) disc": (-2)**2 - 4 * 1 * 5 == -16,
    "(g) rows": synth([1, -1, -7, 1, 6], 3) == ([1, 2, -1, -2], 0) and synth([1, 2, -1, -2], -1) == ([1, 1, -2], 0),
    "(g) factorization": fact_ok(x**4 - x**3 - 7 * x**2 + x + 6, (x - 3) * (x + 1) * (x + 2) * (x - 1)),
    "(g) checks": (x**4 - x**3 - 7 * x**2 + x + 6).subs(x, -2) == 0 and (x**4 - x**3 - 7 * x**2 + x + 6).subs(x, 1) == 0,
    # (h) conceptual: checked against Foerster §7-6 Factor Theorem and §10-4 Remainder Theorem statements;
    # a concrete witness: P = (x+5)(x-4)*q + ... construct one with P(2)=7 to show x+4 need not be a factor
    "(h) witness": (lambda P: P.subs(x, -5) == 0 and P.subs(x, 4) == 0 and P.subs(x, 2) == 7 and P.subs(x, -4) != 0)(
        -(x + 5) * (x - 4) / 2),
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
