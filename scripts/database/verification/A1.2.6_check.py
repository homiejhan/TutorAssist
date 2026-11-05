"""A1.2.6 Rates, Ratios, and Proportions — recompute every rate, proportion solution and conversion."""
from fractions import Fraction as F
from sympy import symbols, Eq, solve, Rational as R

x, y, n, m = symbols('x y n m')
def sol(eq, v):
    s = solve(eq, v); return s[0] if len(s) == 1 else s

# Key idea: 91.80/8.5 = 10.80 ; 45 mi/h -> 66 ft/s
print(F('91.80') / F('8.5') == F('10.80'))
print(F(45*5280, 3600) == 66 and F(60*5280, 3600) == 88)
# Example A
print(sol(Eq(R(2,13), x/26), x) == 4 and F(4, 26) == F(2, 13))
print(F(410) / F('12.5') == F('32.8') and F('32.8') * F('12.5') == 410)
# Example B
print(sol(Eq((x + 2)/5, x/3), x) == 3 and F(3+2, 5) == F(3, 3))
print(sol(Eq(4/(y - 1), 6/(y + 2)), y) == 7 and F(4, 6) == F(6, 9) == F(2, 3))
# Example C: 100 m / 12.5 s -> km/h
print(F(100*3600, 12500) == F('28.8') and F(100) / F('12.5') * 3600 == 28800)
# Practice
print(F(540) / F('7.5') == 72 and 72 * F('7.5') == 540)
print(sol(Eq(R(7,3), 21/x), x) == 9 and F(21, 9) == F(7, 3))
print(sol(Eq(n/8, R(15,6)), n) == 20 and F(20, 8) == F(15, 6))
print(sol(Eq((y + 4)/6, y/2), y) == 2 and F(2+4, 6) == F(2, 2))
print(sol(Eq(3/(m - 2), 5/(m + 4)), m) == 11 and F(3, 9) == F(5, 15))
print(F('2.5') * 60 * 60 == 9000 and F(9000, 3600) == F('2.5'))
print(F(90*1000, 3600) == 25 and 25 * 3600 == 90000)
print(F(3600*3, 5*20) == 108 and (3600 // 5) * 3 // 20 == 108)
