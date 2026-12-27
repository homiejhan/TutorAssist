"""A2.4.5 — recompute candidate lists, zeros and factorizations from the statements."""
from sympy import symbols, Poly, expand, factor_list, solve, I, sqrt, Rational, divisors

x = symbols("x")

def synth(coeffs, c):
    row = [coeffs[0]]
    for a in coeffs[1:]:
        row.append(row[-1] * c + a)
    return row[:-1], row[-1]

def candidates(P):
    p = Poly(P, x)
    a0, an = abs(p.all_coeffs()[-1]), abs(p.all_coeffs()[0])
    s = set()
    for pp in divisors(int(a0)):
        for qq in divisors(int(an)):
            s.add(Rational(pp, qq)); s.add(Rational(-pp, qq))
    return s

def cand_list(*vals):
    s = set()
    for v in vals:
        s.add(Rational(v)); s.add(-Rational(v))
    return s

def fact_ok(P, claimed):
    return expand(P - claimed) == 0 and sum(e for f, e in factor_list(claimed)[1]) == sum(e for f, e in factor_list(P)[1])

def zeros_ok(P, expected):
    sols = set(solve(P, x))
    return len(sols) == len(set(expected)) and all(any((a - b).equals(0) for b in sols) for a in expected)

PA = 6 * x**3 + x**2 - 19 * x + 6
PC = x**3 - x**2 - 8 * x + 12
PD = 2 * x**4 - 3 * x**3 - 7 * x**2 + 2

checks = {
    "A candidates (18)": candidates(PA) == cand_list(1, 2, 3, 6, '1/2', '3/2', '1/3', '2/3', '1/6') and len(candidates(PA)) == 18,
    "B P(1)=-6": PA.subs(x, 1) == -6,
    "B row -2": synth([6, 1, -19, 6], -2) == ([6, -11, 3], 0),
    "B factorization": fact_ok(PA, (x + 2) * (3 * x - 1) * (2 * x - 3)),
    "B zeros": zeros_ok(PA, [-2, Rational(1, 3), Rational(3, 2)]),
    "C rows": synth([1, -1, -8, 12], 2) == ([1, 1, -6], 0) and synth([1, 1, -6], 2) == ([1, 3], 0),
    "C factorization": fact_ok(PC, (x - 2)**2 * (x + 3)),
    "D candidates": candidates(PD) == cand_list(1, 2, '1/2'),
    "D rows": synth([2, -3, -7, 0, 2], -1) == ([2, -5, -2, 2], 0) and synth([2, -5, -2, 2], Rational(1, 2)) == ([2, -4, -4], 0),
    "D zeros": zeros_ok(PD, [-1, Rational(1, 2), 1 + sqrt(3), 1 - sqrt(3)]),
    "D factorization": fact_ok(PD, (x + 1) * (2 * x - 1) * (x**2 - 2 * x - 2)),
    "gold x^3+2x-5 no rational": all((x**3 + 2 * x - 5).subs(x, c) != 0 for c in candidates(x**3 + 2 * x - 5)),
    # practice
    "(a)": candidates(2 * x**3 - 9 * x**2 + 7 * x + 6) == cand_list(1, 2, 3, 6, '1/2', '3/2') and len(candidates(2 * x**3 - 9 * x**2 + 7 * x + 6)) == 12,
    "(b)": candidates(3 * x**4 + x**2 - 4 * x + 10) == cand_list(1, 2, 5, 10, '1/3', '2/3', '5/3', '10/3') and len(candidates(3 * x**4 + x**2 - 4 * x + 10)) == 16,
    "(c)": synth([1, -2, -5, 6], 1) == ([1, -1, -6], 0) and fact_ok(x**3 - 2 * x**2 - 5 * x + 6, (x - 1) * (x - 3) * (x + 2)),
    "(d)": synth([2, -9, 7, 6], 2) == ([2, -5, -3], 0) and fact_ok(2 * x**3 - 9 * x**2 + 7 * x + 6, (x - 2) * (2 * x + 1) * (x - 3))
           and (2 * x**3 - 9 * x**2 + 7 * x + 6).subs(x, Rational(-1, 2)) == 0,
    "(e)": synth([1, -5, 3, 9], 3) == ([1, -2, -3], 0) and synth([1, -2, -3], 3) == ([1, 1], 0) and fact_ok(x**3 - 5 * x**2 + 3 * x + 9, (x - 3)**2 * (x + 1)),
    "(f)": (3 * x**3 - 7 * x**2 + 8 * x - 2).subs(x, 1) == 2 and synth([3, -7, 8, -2], Rational(1, 3)) == ([3, -6, 6], 0)
           and fact_ok(3 * x**3 - 7 * x**2 + 8 * x - 2, (3 * x - 1) * (x**2 - 2 * x + 2))
           and zeros_ok(3 * x**3 - 7 * x**2 + 8 * x - 2, [Rational(1, 3), 1 + I, 1 - I]),
    "(f) candidates": candidates(3 * x**3 - 7 * x**2 + 8 * x - 2) == cand_list(1, 2, '1/3', '2/3'),
    "(g)": synth([1, -1, -5, 3, 6], -1) == ([1, -2, -3, 6], 0) and synth([1, -2, -3, 6], 2) == ([1, 0, -3], 0)
           and fact_ok(x**4 - x**3 - 5 * x**2 + 3 * x + 6, (x + 1) * (x - 2) * (x**2 - 3))
           and zeros_ok(x**4 - x**3 - 5 * x**2 + 3 * x + 6, [-1, 2, sqrt(3), -sqrt(3)]),
    "(h) values": [(x**3 + 2 * x - 5).subs(x, c) for c in (1, -1, 5, -5)] == [-2, -8, 130, -140]
                  and (x**3 + 2 * x - 5).subs(x, 2) == 7 and candidates(x**3 + 2 * x - 5) == cand_list(1, 5),
    "(h) real root in (1,2)": any(1 < r < 2 for r in [s for s in solve(x**3 + 2 * x - 5, x) if s.is_real]),
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
