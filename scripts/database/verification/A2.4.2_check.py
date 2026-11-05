"""A2.4.2 — recompute every solution set from the equation statement with sympy."""
from sympy import symbols, solve, sqrt, I, Rational, S, simplify, expand

x = symbols("x")

def solset(eq, expected, real_only=False):
    sols = set(solve(eq, x))
    exp = set(expected)
    return all(any(simplify(a - b) == 0 for b in sols) for a in exp) and len(sols) == len(exp)

def real_solset(eq, expected):
    """for equations with sqrt(x): sympy solves over reals with domain restriction."""
    sols = set(solve(eq, x))
    exp = set(expected)
    # also verify each expected satisfies the equation and each sympy solution is in expected
    return sols == exp and all(simplify(eq.subs(x, v)) == 0 for v in exp)

checks = {
    "A x^4-11x^2+18": solset(x**4 - 11 * x**2 + 18, [-3, 3, sqrt(2), -sqrt(2)]),
    "B x+2sqrt(x)-8": real_solset(x + 2 * sqrt(x) - 8, [4]),
    "B 16 is extraneous": simplify((x + 2 * sqrt(x) - 8).subs(x, 16)) == 16,
    "C 2x^3-54": solset(2 * x**3 - 54, [3, (-3 + 3 * I * sqrt(3)) / 2, (-3 - 3 * I * sqrt(3)) / 2]),
    "D x^3+4x^2-9x-36": solset(x**3 + 4 * x**2 - 9 * x - 36, [-4, 3, -3]),
    "(a) x^4-17x^2+16": solset(x**4 - 17 * x**2 + 16, [-4, -1, 1, 4]),
    "(b) x^4+3x^2-10": solset(x**4 + 3 * x**2 - 10, [sqrt(2), -sqrt(2), I * sqrt(5), -I * sqrt(5)]),
    "(c) x-6sqrt(x)+8": real_solset(x - 6 * sqrt(x) + 8, [4, 16]),
    "(d) 2x-5sqrt(x)-3": real_solset(2 * x - 5 * sqrt(x) - 3, [9]),
    "(d) 1/4 extraneous": simplify((2 * x - 5 * sqrt(x) - 3).subs(x, Rational(1, 4))) != 0,
    "(e) (x^2-2x)^2-11(x^2-2x)+24": solset((x**2 - 2 * x)**2 - 11 * (x**2 - 2 * x) + 24, [-2, -1, 3, 4]),
    "(f) 3x^3+81": solset(3 * x**3 + 81, [-3, (3 + 3 * I * sqrt(3)) / 2, (3 - 3 * I * sqrt(3)) / 2]),
    "(g) x^3-5x^2-4x+20": solset(x**3 - 5 * x**2 - 4 * x + 20, [-2, 2, 5]),
    "(h) x(x-3)(x+3)=16x": solset(expand(x * (x - 3) * (x + 3)) - 16 * x, [0, 5, -5]),
    "(h) volume 80": 5 * 2 * 8 == 80 and 16 * 5 == 80,
    # common-mistakes claim
    "mistake x^3-16x": solset(x**3 - 16 * x, [0, 4, -4]),
    "mistake x^3-4x^2+3 has root 1": simplify((x**3 - 4 * x**2 + 3).subs(x, 1)) == 0
        and expand((x - 1) * (x**2 - 3 * x - 3)) == x**3 - 4 * x**2 + 3,
}
for k, v in checks.items():
    print(v, k)
print("ALL", all(checks.values()))
