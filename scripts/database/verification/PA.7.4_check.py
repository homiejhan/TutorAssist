# PA.7.4 Multiplying and Dividing Integers — recompute from the problem statements.
# Sign rules checked against Jacobs-EA Ch. 3 L. 5 p. 131–132 and L. 6 p. 136; even/odd count per Blakely §1.1 p. 5.
from fractions import Fraction as F
def sign_rule_prod(*xs):
    neg = sum(1 for x in xs if x < 0); mag = 1
    for x in xs: mag *= abs(x)
    return -mag if neg % 2 else mag
def sign_rule_div(a, b):
    q = F(abs(a), abs(b)); return -q if (a < 0) != (b < 0) else q

# Example A
print(sign_rule_prod(6, -7) == -42 == 6 * -7, sign_rule_prod(-8, -5) == 40, -9 * 0 == 0, sign_rule_prod(-2, -3, -4) == -24 == (-2) * (-3) * (-4))
# Example B
print(sign_rule_div(-54, 6) == -9, sign_rule_div(-72, -8) == 9, sign_rule_div(45, -9) == -5, F(0, -5) == 0)
# Example C
print((-5) ** 2 == 25, (-5) ** 3 == -125, -5 ** 2 == -25, (-1) ** 10 == 1, (-1) ** 7 == -1)
# Example D
print(4 - 3 * (-6) == 22, F((-7 + 3) ** 2 - 20, -4) == 1)
# Key idea examples
print(3 * (-4) == -12, 4 * (-3) == -12, -4 * (-3) == 12, (-2)**2 == 4, (-2)**3 == -8, (-2)**4 == 16, -2**4 == -16, 5 * (-3)**2 == 45)

# Practice
print(7 * -6 == -42, -9 * -4 == 36, -1 * 15 == -15)
print(F(-63, 7) == -9, F(-84, -12) == 7, F(0, -6) == 0)
print((-3) * (-5) * (-2) == -30, (-1) * (-2) * (-4) * (-5) == 40 == 1 * 2 * 4 * 5)
# Watch-out box: (-1)(-2)(-3)(-4) = 24
print((-1) * (-2) * (-3) * (-4) == 24)
print((-4) ** 2 == 16, -4 ** 2 == -16, (-2) ** 5 == -32, (-1) ** 20 == 1)
print(5 - 2 * (-7) == 19)
print(F(-18, -3) + (-4) ** 2 * (-1) == -10)
print(F((-6) ** 2 - 12, -3 - 5) == -3)
print(6 * (-25) == -150, F(-350, -25) == 14)
