"""PA.6.6 Simple Interest — recompute every example and answer-key value from the problem statements (I = Prt)."""
from fractions import Fraction as F
from sympy import symbols, Eq, solve, Rational as R

def I(P, r, t):
    return F(str(P)) * F(str(r)) / 100 * F(str(t))   # r given as a percent

x = symbols('x')
def S(eq):
    s = solve(eq, x); assert len(s) == 1; return F(str(s[0]))

# Holt glossary example: $100 at 5% for 2 years
print(I(100, 5, 2) == 10)
# Gold-box claims
print(800 * 5 * 2 == 8000 and F(9, 12) == F("0.75"))
# Example A
print(I(1500, 4, 3) == 180 and 1500 + 180 == 1680 and I(1500, 4, 1) == 60)
# Example B: 8 months
print(F(8, 12) == F(2, 3) and I(2400, "7.5", F(2, 3)) == 120 and 2400 + 120 == 2520 and I(2400, "7.5", 1) == 180)
# Example C: rate
print(S(Eq(384, 3200 * x * 4)) == F("0.03"))
# Example D: time, principal
print(S(Eq(1200, 5000 * R(6, 100) * x)) == 4 and S(Eq(90, x * R(5, 100) * 2)) == 900)
# Mistake-box claims
print(1500 * 4 * 3 == 18000 and F(18000, 1500) == 12 and F(384, 12800) == F("0.03"))
# (a)-(h)
print(I(800, 5, 2) == 80)
print(I(2500, "3.6", 4) == 360 and 2500 + 360 == 2860)
print(I(1200, 6, F(9, 12)) == 54)
print(S(Eq(560, 4000 * x * 2)) == F("0.07"))
print(S(Eq(1350, 6000 * R(45, 1000) * x)) == 5)
print(S(Eq(126, x * R(42, 1000) * 3)) == 1000)
tot = 3600 + I(3600, 8, F(18, 12))
print(I(3600, 8, F(18, 12)) == 432 and tot == 4032 and tot / 18 == 224)
print(I(2000, 3, 5) == 300 and I(2000, 4, 3) == 240 and 300 - 240 == 60)
