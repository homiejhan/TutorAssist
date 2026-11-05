"""A1.2.2 Variables on Both Sides — re-solve every equation from its statement; identities/no-solution via sympy."""
from sympy import symbols, Eq, solve, Rational as R, simplify, S

x, n, t, m, b, c, w, y, p = symbols('x n t m b c w y p')

def classify(lhs, rhs, var):
    d = simplify(lhs - rhs)
    if d == 0:
        return 'identity'
    s = solve(Eq(lhs, rhs), var)
    if not s:
        return 'none'
    return s[0]

# gold box: 3x + 2 = x + 2 has exactly one solution, 0
print(classify(3*x + 2, x + 2, x) == 0)
# Examples
print(classify(7*x - 4, 3*x + 20, x) == 6 and 7*6 - 4 == 38 == 3*6 + 20)
print(classify(4*(n + 2), 7 - (n - 6), n) == 1 and 4*(1+2) == 12 == 7 - (1 - 6))
print(classify(5*(t + 2) - 3, 2*t + 7 + 3*t, t) == 'identity')
print(classify(6*m - (2*m + 1), 4*m + 9, m) == 'none' and simplify((4*m + 9) - (6*m - (2*m + 1))) == 10)
# Practice
print(classify(9*x - 7, 5*x + 13, x) == 5 and 9*5 - 7 == 38 == 5*5 + 13)
print(classify(2*b + 15, 7*b - 20, b) == 7 and 2*7 + 15 == 29 == 7*7 - 20)
print(classify(4*(c - 3), 2*c + 6, c) == 9 and 4*6 == 24 == 18 + 6)
print(classify(5 - 2*(w + 1), 3*w - 7, w) == 2 and 5 - 2*3 == -1 == 3*2 - 7)
print(classify(8*y + 3 - 2*y, 6*y + 3, y) == 'identity')
print(classify(3*(p + 4), 3*p - 5, p) == 'none' and simplify(3*(p + 4) - (3*p - 5)) == 17)
print(classify(R('0.5')*x + 7, R('1.2')*x - R('0.7'), x) == 11 and R('0.5')*11 + 7 == R('12.5') == R('1.2')*11 - R('0.7'))
print(classify(50 + 20*m, 30*m, m) == 5 and 30*5 == 150 == 50 + 20*5)
