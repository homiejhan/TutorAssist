"""A1.6.5 Applications of Linear Systems — recompute every example and answer-key result from the story."""
from sympy import symbols, Eq, solve, Rational
x, y = symbols("x y")


def sol(e1, e2):
    s = solve([e1, e2], [x, y], dict=True)
    return (s[0][x], s[0][y]) if s else None


R = []
# Ex A: cost 150 + 6x, income 11x
R.append(("Ex A (30, 330)", sol(Eq(y, 150 + 6*x), Eq(y, 11*x)) == (30, 330)))
# Ex B(i): tickets
R.append(("Ex B(i) (110,70)", sol(Eq(x + y, 180), Eq(4*x + 7*y, 930)) == (110, 70)))
R.append(("Ex B(i) 3a=210", -720 + 930 == 210))
# Ex B(ii): saline
sB = sol(Eq(x + y, 50), Eq(Rational(20, 100)*x + Rational(45, 100)*y, Rational(30, 100)*50))
R.append(("Ex B(ii) (30,20)", sB == (30, 20)))
R.append(("Ex B(ii) 0.25y=5", Rational(30, 100)*50 - Rational(20, 100)*50 == 5 and Rational(45, 100) - Rational(20, 100) == Rational(25, 100)))
# Ex C: interest
sC = sol(Eq(x + y, 6000), Eq(Rational(3, 100)*x + Rational(5, 100)*y, 260))
R.append(("Ex C (2000,4000)", sC == (2000, 4000)))
R.append(("Ex C 0.02y=80", 260 - Rational(3, 100)*6000 == 80))
# Ex D: plane
sD = sol(Eq(4*(x + y), 1200), Eq(5*(x - y), 1200))
R.append(("Ex D (270,30)", sD == (270, 30)))
# Practice
R.append(("(a) 15 nickels 13 dimes", sol(Eq(x + y, 28), Eq(Rational(5, 100)*x + Rational(10, 100)*y, Rational(205, 100))) == (15, 13)))
R.append(("(b) pretzel 2.5 lemonade 3", sol(Eq(3*x + 2*y, Rational(27, 2)), Eq(x + 4*y, Rational(29, 2))) == (Rational(5, 2), 3)))
R.append(("(b) 43.5-10L", 3*Rational(29, 2) == Rational(87, 2) and 3*(-4) + 2 == -10))
R.append(("(c) (42,147)", sol(Eq(y, 84 + Rational(3, 2)*x), Eq(y, Rational(7, 2)*x)) == (42, 147)))
R.append(("(d) (25,15)", sol(Eq(x + y, 40), Eq(Rational(1, 10)*x + Rational(1, 2)*y, Rational(1, 4)*40)) == (25, 15)))
R.append(("(d) 0.40y=6", Rational(1, 4)*40 - Rational(1, 10)*40 == 6))
R.append(("(e) (12,8)", sol(Eq(x + y, 20), Eq(9*x + 14*y, 11*20)) == (12, 8)))
R.append(("(e) 5y=40", 220 - 9*20 == 40))
R.append(("(f) (4000,5000)", sol(Eq(x + y, 9000), Eq(Rational(2, 100)*x + Rational(6, 100)*y, 380)) == (4000, 5000)))
R.append(("(f) 0.04y=200", 380 - Rational(2, 100)*9000 == 200))
R.append(("(g) (15,3)", sol(Eq(2*(x + y), 36), Eq(3*(x - y), 36)) == (15, 3)))
# (h): system only; the right-hand side 0.25*200 = 50 — conceptual meaning checked against Blakely §7.4 Ex 3 (amount column adds; quantity column adds)
R.append(("(h) 0.25*200=50", Rational(25, 100)*200 == 50))
# Watch-out (mixed units): 0.25x + 0.10y = 3.15 and 25x + 10y = 315 are the same equation in dollars and in cents
R.append(("mixed-units bullet", 100*(Rational(25, 100)*x + Rational(10, 100)*y - Rational(315, 100)) == 25*x + 10*y - 315))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
