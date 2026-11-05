"""A2.4.7 — recompute sign-reversal counts, possibility tables, bounds and zeros from the statements."""
from sympy import symbols, Poly, expand, nroots, factor_list, Rational, solve, re, im

x = symbols("x")

def reversals(P):
    cs = [c for c in Poly(P, x).all_coeffs() if c != 0]
    return sum(1 for a, b in zip(cs, cs[1:]) if (a > 0) != (b > 0))

def descartes_table(P):
    n = Poly(P, x).degree()
    rp, rn = reversals(P), reversals(P.subs(x, -x))
    pos = list(range(rp, -1, -2)); neg = list(range(rn, -1, -2))
    return {(p, q, n - p - q) for p in pos for q in neg if n - p - q >= 0 and (n - p - q) % 2 == 0}

def synth(coeffs, c):
    row = [coeffs[0]]
    for a in coeffs[1:]:
        row.append(row[-1] * c + a)
    return row

def is_upper(P, c):
    row = synth(Poly(P, x).all_coeffs(), c)
    return c > 0 and all(v >= 0 for v in row)

def is_lower(P, c):
    row = synth(Poly(P, x).all_coeffs(), c)
    # zeros may take either sign: check alternation ignoring zeros is sufficient here (no zeros appear in our rows)
    signs = [1 if v > 0 else -1 for v in row]
    return c < 0 and all(a != b for a, b in zip(signs, signs[1:]))

def real_zeros(P):
    return [complex(r).real for r in nroots(Poly(P, x)) if abs(complex(r).imag) < 1e-9]

def actual_counts(P):
    rz = real_zeros(P); n = Poly(P, x).degree()
    p = sum(1 for r in rz if r > 0); q = sum(1 for r in rz if r < 0)
    return (p, q, n - p - q)

PA = x**4 - 3 * x**3 + x**2 + 2 * x - 6
PB = 2 * x**3 - 7 * x**2 + 7 * x - 2
PC = x**3 - 3 * x**2 - 6 * x + 4

checks = {
    "A reversals 3 and 1": reversals(PA) == 3 and reversals(PA.subs(x, -x)) == 1,
    "A table": descartes_table(PA) == {(3, 1, 0), (1, 1, 2)},
    "A actual counts in table": actual_counts(PA) in descartes_table(PA),
    "B reversals 3 and 0": reversals(PB) == 3 and reversals(PB.subs(x, -x)) == 0,
    "B row": synth([2, -7, 7, -2], 1) == [2, -5, 2, 0],
    "B zeros": set(solve(PB, x)) == {1, 2, Rational(1, 2)},
    "B factorization": expand((x - 1) * (2 * x - 1) * (x - 2) - PB) == 0,
    "C rows": synth([1, -3, -6, 4], 4) == [1, 1, -2, -4] and synth([1, -3, -6, 4], 5) == [1, 2, 4, 24]
              and synth([1, -3, -6, 4], -1) == [1, -4, -2, 6] and synth([1, -3, -6, 4], -2) == [1, -5, 4, -4],
    "C bounds": is_upper(PC, 5) and not is_upper(PC, 4) and is_lower(PC, -2) and not is_lower(PC, -1),
    "C values": [PC.subs(x, v) for v in (-2, -1, 0, 1, 4, 5)] == [-4, 6, 4, -4, -4, 24],
    "C zeros inside": all(-2 < r < 5 for r in real_zeros(PC)) and len(real_zeros(PC)) == 3,
    "mistake x^4-3x^2+2 reversals": reversals(x**4 - 3 * x**2 + 2) == 2,
    # practice
    "(a)": descartes_table(x**3 + 2 * x**2 - 5 * x + 1) == {(2, 1, 0), (0, 1, 2)},
    "(b)": descartes_table(x**4 + 3 * x**2 + 2 * x - 7) == {(1, 1, 2)},
    "(c)": descartes_table(x**5 - 4 * x**3 + x**2 - 3 * x + 2) == {(4, 1, 0), (2, 1, 2), (0, 1, 4)},
    "(d)": reversals(x**4 + 5 * x**2 + 3) == 0 and reversals((x**4 + 5 * x**2 + 3).subs(x, -x)) == 0 and real_zeros(x**4 + 5 * x**2 + 3) == [],
    "(e)": synth([1, -2, -7, 2], 4) == [1, 2, 1, 6] and synth([1, -2, -7, 2], -3) == [1, -5, 8, -22]
           and is_upper(x**3 - 2 * x**2 - 7 * x + 2, 4) and is_lower(x**3 - 2 * x**2 - 7 * x + 2, -3),
    "(f) rows": synth([2, 1, -7, -3], 1) == [2, 3, -4, -7] and synth([2, 1, -7, -3], 2) == [2, 5, 3, 3]
                and synth([2, 1, -7, -3], -1) == [2, -1, -6, 3] and synth([2, 1, -7, -3], -2) == [2, -3, -1, -1]
                and synth([2, 1, -7, -3], -3) == [2, -5, 8, -27],
    "(f) bounds": is_upper(2 * x**3 + x**2 - 7 * x - 3, 2) and not is_upper(2 * x**3 + x**2 - 7 * x - 3, 1)
                  and is_lower(2 * x**3 + x**2 - 7 * x - 3, -3) and not is_lower(2 * x**3 + x**2 - 7 * x - 3, -2) and not is_lower(2 * x**3 + x**2 - 7 * x - 3, -1),
    "(f) values": [(2 * x**3 + x**2 - 7 * x - 3).subs(x, v) for v in (-2, -1, 0, 1, 2)] == [-1, 3, -3, -7, 3],
    "(g)": descartes_table(x**3 - 4 * x**2 + x + 6) == {(2, 1, 0), (0, 1, 2)} and synth([1, -4, 1, 6], 4) == [1, 0, 1, 10]
           and synth([1, -4, 1, 6], -1) == [1, -5, 6, 0] and set(solve(x**3 - 4 * x**2 + x + 6, x)) == {-1, 2, 3},
    "(h) rows": synth([3, -2, 0, 1, -8], 2) == [3, 4, 8, 17, 26] and synth([3, -2, 0, 1, -8], -2) == [3, -8, 16, -31, 54],
    "(h) bounds and counts": is_upper(3 * x**4 - 2 * x**3 + x - 8, 2) and is_lower(3 * x**4 - 2 * x**3 + x - 8, -2)
                             and reversals(3 * x**4 - 2 * x**3 + x - 8) == 3 and reversals((3 * x**4 - 2 * x**3 + x - 8).subs(x, -x)) == 1
                             and all(-2 < r < 2 for r in real_zeros(3 * x**4 - 2 * x**3 + x - 8))
                             and sum(1 for r in real_zeros(3 * x**4 - 2 * x**3 + x - 8) if r < 0) == 1,
    "(h) values": (3 * x**4 - 2 * x**3 + x - 8).subs(x, -2) == 54 and (3 * x**4 - 2 * x**3 + x - 8).subs(x, -1) == -4,
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
