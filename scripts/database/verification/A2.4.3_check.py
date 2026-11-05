"""A2.4.3 — recompute every synthetic-division/substitution result from the problem statement."""
from sympy import symbols, Poly, div, expand, Rational, solve

x, k = symbols("x k")

def synth(coeffs, c):
    """independent implementation: returns (bottom row, remainder)."""
    row = [coeffs[0]]
    for a in coeffs[1:]:
        row.append(row[-1] * c + a)
    return row[:-1], row[-1]

def divcheck(P, c, Q_claimed, R_claimed):
    q, r = div(Poly(P, x), Poly(x - c, x))
    return q.as_expr() == expand(Q_claimed) and r.as_expr() == R_claimed and expand((x - c) * Q_claimed + R_claimed - P) == 0

PA = 2 * x**3 - 5 * x**2 + 3 * x - 7
PC = x**4 - 2 * x**2 + 5 * x - 1

checks = {
    "nested form": expand(((2 * x - 5) * x + 3) * x - 7 - PA) == 0,
    "A P(3)=11": PA.subs(x, 3) == 11,
    "A table row": synth([2, -5, 3, -7], 3) == ([2, 1, 6], 11),
    "A products 6,3,18": [2 * 3, 1 * 3, 6 * 3] == [6, 3, 18],
    "B identity": divcheck(PA, 3, 2 * x**2 + x + 6, 11),
    "C table": synth([1, 0, -2, 5, -1], -3) == ([1, -3, 7, -16], 47),
    "C products": [1 * -3, -3 * -3, 7 * -3, -16 * -3] == [-3, 9, -21, 48],
    "C identity": divcheck(PC, -3, x**3 - 3 * x**2 + 7 * x - 16, 47),
    "C P(-3)=47": PC.subs(x, -3) == 47,
    # practice
    "(a)": synth([1, 3, -4, -5], 2) == ([1, 5, 6], 7) and (x**3 + 3 * x**2 - 4 * x - 5).subs(x, 2) == 7,
    "(b)": synth([2, -1, 0, 3, -8], -1) == ([2, -3, 3, 0], -8) and (2 * x**4 - x**3 + 3 * x - 8).subs(x, -1) == -8,
    "(c)": synth([1, 0, -7, 6], 2) == ([1, 2, -3], 0) and divcheck(x**3 - 7 * x + 6, 2, x**2 + 2 * x - 3, 0),
    "(d)": synth([3, 2, -5, 4], -1) == ([3, -1, -4], 8) and divcheck(3 * x**3 + 2 * x**2 - 5 * x + 4, -1, 3 * x**2 - x - 4, 8),
    "(e)": synth([2, 0, -3, 1, -10], 2) == ([2, 4, 5, 11], 12) and divcheck(2 * x**4 - 3 * x**2 + x - 10, 2, 2 * x**3 + 4 * x**2 + 5 * x + 11, 12),
    "(f)": synth([1, -2, -9, 4], -2) == ([1, -4, -1], 6) and divcheck(x**3 - 2 * x**2 - 9 * x + 4, -2, x**2 - 4 * x - 1, 6),
    "(g) k=2": solve((x**3 + k * x**2 - 3 * x + 2).subs(x, 2) - 12, k) == [2],
    "(g) symbolic row": synth([1, k, -3, 2], 2)[1].expand() == 4 * k + 4,
}
for kk, v in checks.items():
    print(v, kk)
print("ALL", all(checks.values()))
