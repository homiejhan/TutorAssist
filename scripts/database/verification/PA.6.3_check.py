"""PA.6.3 Solving Percent Problems — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F
from sympy import symbols, Eq, solve, Rational as R, nsimplify

x = symbols('x')
def S(eq):  # solve and return Fraction
    s = solve(eq, x); assert len(s) == 1; return F(str(s[0]))

# Key idea / gold / mistake claims
print(S(Eq(x / 150, R(30, 100))) == 45 and S(Eq(R(18, 24), x / 100)) == 75 and S(Eq(R(36) / x, R(45, 100))) == 80)
print(F(12, 48) == F(25, 100) and F(48, 12) == F(400, 100))
print(F(21, 60) == F(35, 100))
# Example A: 21 is what percent of 60
print(S(Eq(R(21, 60), x / 100)) == 35)
# Example B: 54 is 72% of what
print(S(Eq(54, R(72, 100) * x)) == 75)
# Example C: 7.5% of 240
print(S(Eq(x, R(75, 1000) * 240)) == 18 and S(Eq(R(18, 240), x / 100)) == F("7.5"))
# Example D: 6300 is 42% of goal
print(S(Eq(R(6300) / x, R(42, 100))) == 15000)
# (a)-(h)
print(S(Eq(x, R(40, 100) * 95)) == 38)
print(S(Eq(R(12, 48), x / 100)) == 25)
print(S(Eq(27, R(30, 100) * x)) == 90)
print(S(Eq(R(45, 36), x / 100)) == 125)
print(S(Eq(R(54, 10), R(45, 1000) * x)) == 120)
print(S(Eq(R(2, 250), x / 100)) == F("0.8"))
print(S(Eq(R(63, 84), x / 100)) == 75)
print(S(Eq(528, R(32, 100) * x)) == 1650)
