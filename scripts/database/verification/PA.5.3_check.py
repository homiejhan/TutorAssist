"""PA.5.3 Solving Proportions — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F
from sympy import symbols, Eq, solve, Rational as R

x = symbols('x')
# Example A
print((F(9, 12) == F(15, 20)) is True and 9 * 20 == 180 and 12 * 15 == 180)
print((F(4, 6) == F(10, 14)) is False and 4 * 14 == 56 and 6 * 10 == 60)
# Example B
print(solve(Eq(R(5, 8), x / 40), x) == [25])
print(solve(Eq(6 / x, R(9, 24)), x) == [16])
# Example C
print(solve(Eq(R(45, 10) / x, R(3, 10)), x) == [15])
# Example D: 2:27, 135 students
print(solve(Eq(R(2, 27), x / 135), x) == [10])
# (a), (b)
print(F(6, 9) == F(10, 15) and 6 * 15 == 90 == 9 * 10)
print(F(8, 12) != F(14, 20) and 8 * 20 == 160 and 12 * 14 == 168)
# (c)-(f)
print(solve(Eq(R(5, 6), x / 42), x) == [35] and 42 == 6 * 7 and F(35, 42) == F(5, 6))
print(solve(Eq(x / 15, R(8, 6)), x) == [20])
print(solve(Eq(9 / x, R(12, 20)), x) == [15])
print(solve(Eq(R(25, 10) / 4, x / 10), x) == [R(25, 4)] and F(25, 4) == F('6.25'))
# (g) 7 gal / 203 mi = g / 348 mi
print(solve(Eq(R(7, 203), x / 348), x) == [12] and 203 == 7 * 29 and 348 == 12 * 29)
# (h) cats 4 of every 9 animals, 54 animals (part-to-whole); Ty's 4/5 = c/54 gives a different, wrong value
print(solve(Eq(R(4, 9), x / 54), x) == [24] and 54 == 9 * 6 and 54 - 24 == 30 and F(24, 30) == F(4, 5)
      and solve(Eq(R(4, 5), x / 54), x) != [24])
# Mistake box claims: cats:dogs 3:5 of 40 -> 3/8 = c/40; 3/7 = x/28 -> 7x = 84 -> x = 12
print(solve(Eq(R(3, 8), x / 40), x) == [15] and 3 * 28 == 84 and solve(Eq(7 * x, 84), x) == [12] == solve(Eq(R(3, 7), x / 28), x))
# Mistake box claim: 2/27 = 135/t -> t = 1822.5
print(solve(Eq(R(2, 27), 135 / x), x) == [R(3645, 2)] and F(3645, 2) == F('1822.5'))
