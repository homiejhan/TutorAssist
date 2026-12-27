"""A2.4.6 — recompute zeros, multiplicities and built polynomials from the statements."""
from sympy import symbols, expand, roots, solve, I, sqrt, Poly, factor_list, simplify

x = symbols("x")

def synth(coeffs, c):
    row = [coeffs[0]]
    for a in coeffs[1:]:
        row.append(row[-1] * c + a)
    return row[:-1], row[-1]

def root_mult(P, expected):
    """expected: dict zero->multiplicity; compare with sympy roots()."""
    r = roots(Poly(P, x))
    if sum(r.values()) != Poly(P, x).degree():
        return False
    return len(r) == len(expected) and all(any(simplify(k - e) == 0 and m == expected[e] for e in expected) for k, m in r.items())

PA = x**4 - 2 * x**3 + 5 * x**2 - 8 * x + 4
PB = x**3 - 3 * x**2 + x + 5
PC_claim = x**4 - 8 * x**3 + 26 * x**2 - 48 * x + 45
PD_claim = -2 * x**3 + 8 * x**2 - 4 * x - 8

checks = {
    "A rows": synth([1, -2, 5, -8, 4], 1) == ([1, -1, 4, -4], 0) and synth([1, -1, 4, -4], 1) == ([1, 0, 4], 0),
    "A zeros": root_mult(PA, {1: 2, 2 * I: 1, -2 * I: 1}),
    "A factorization": expand((x - 1)**2 * (x - 2 * I) * (x + 2 * I) - PA) == 0,
    "B 2+i is a zero": simplify(PB.subs(x, 2 + I)) == 0,
    "B quadratic factor": expand((x - (2 + I)) * (x - (2 - I))) == x**2 - 4 * x + 5,
    "B zeros": root_mult(PB, {2 + I: 1, 2 - I: 1, -1: 1}),
    "C built poly": expand((x - 3)**2 * (x**2 - 2 * x + 5)) == PC_claim,
    "C zeros": root_mult(PC_claim, {3: 2, 1 - 2 * I: 1, 1 + 2 * I: 1}),
    "C check P(3)": PC_claim.subs(x, 3) == 0 and 81 - 216 + 234 - 144 + 45 == 0,
    "C (1-2i)^2": expand((1 - 2 * I)**2) == -3 - 4 * I,
    "D radical pair": expand((x - (1 + sqrt(3))) * (x - (1 - sqrt(3)))) == x**2 - 2 * x - 2,
    "D built poly": expand(-2 * (x - 2) * (x**2 - 2 * x - 2)) == PD_claim and PD_claim.subs(x, 0) == -8,
    "D zeros": root_mult(PD_claim, {2: 1, 1 + sqrt(3): 1, 1 - sqrt(3): 1}),
    "D a=-2": solve(symbols('a') * 4 + 8, symbols('a')) == [-2],
    # common mistakes
    "x^2-ix zeros": set(solve(x**2 - I * x, x)) == {0, I},
    "(x-2)(x-(1+2i)) coefficient": Poly(expand((x - 2) * (x - (1 + 2 * I))), x).all_coeffs()[1] == -(3 + 2 * I),
    # practice
    "(a)": Poly(expand((x + 2)**3 * (x - 5) * (x**2 + 9)), x).degree() == 6 and root_mult(expand((x + 2)**3 * (x - 5) * (x**2 + 9)), {-2: 3, 5: 1, 3 * I: 1, -3 * I: 1}),
    "(b)": root_mult(x**3 + x**2 + 4 * x + 4, {-1: 1, 2 * I: 1, -2 * I: 1}),
    "(c) rows": synth([1, -6, 13, -12, 4], 1) == ([1, -5, 8, -4], 0) and synth([1, -5, 8, -4], 1) == ([1, -4, 4], 0),
    "(c)": root_mult(x**4 - 6 * x**3 + 13 * x**2 - 12 * x + 4, {1: 2, 2: 2}),
    "(d)": root_mult(x**3 - 2 * x**2 + 9 * x - 18, {3 * I: 1, -3 * I: 1, 2: 1}),
    "(e)": root_mult(x**3 + x**2 - x + 15, {1 + 2 * I: 1, 1 - 2 * I: 1, -3: 1}),
    "(f)": expand((x + 1) * (x - 2) * (x**2 + 1)) == x**4 - x**3 - x**2 - x - 2 and root_mult(x**4 - x**3 - x**2 - x - 2, {-1: 1, 2: 1, I: 1, -I: 1}),
    "(g)": expand((x - 4)**2 * (x**2 - 4 * x - 1)) == x**4 - 12 * x**3 + 47 * x**2 - 56 * x - 16
           and root_mult(x**4 - 12 * x**3 + 47 * x**2 - 56 * x - 16, {4: 2, 2 - sqrt(5): 1, 2 + sqrt(5): 1})
           and (x**4 - 12 * x**3 + 47 * x**2 - 56 * x - 16).subs(x, 4) == 0 and 256 - 768 + 752 - 224 - 16 == 0,
    # (h) conceptual: checked against Stewart's Conjugate Zeros Theorem (p. 297) and Zeros Theorem (p. 295):
    # non-real zeros pair up => even count; 5 - even >= 1.  Witness: degree-5 real poly with exactly 2 non-real zeros:
    "(h) witness": root_mult(expand(x * (x - 1) * (x - 2) * (x**2 + 1)), {0: 1, 1: 1, 2: 1, I: 1, -I: 1}),
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
