# PA.7.5 Rational Numbers — recompute from the problem statements with fractions.
# Definition and comparison checked against Jacobs-EA Ch. 4 L. 1 pp. 150–152 (rational = quotient of two
# integers; larger = to the right; every positive > every negative).
from fractions import Fraction as F
# Example A
print(F("0.45") == F(9, 20), -(3 + F(1, 2)) == F(-7, 2), F(-8, 1) == -8, F(9, 20) == F("0.45"), F(-7, 2) == F("-3.5"))
# Example B
B = [F("-2.5"), F(3, 4), -(1 + F(1, 3)), F("1.8")]
print(sorted(B) == [F("-2.5"), -(1 + F(1, 3)), F(3, 4), F("1.8")])
# Example C
print(F("-4.3") < F("-4.2"), F(-3, 4) < F(-2, 3), F(3, 4) == F(9, 12), F(2, 3) == F(8, 12), F("0.05") > F("-0.5"))
# Example D
print(abs(F("-2.75")) == F("2.75"), abs(F(-5, 8)) == F(5, 8), -abs(F("-1.2")) == F("-1.2"), F("-8.75") > F("-12.50"), abs(F("-12.50")) > abs(F("-8.75")))
# Key idea facts
print(F(-3, 4) == F(3, -4) == -F(3, 4), F(-3, -4) == F(3, 4), F("0.3") == F(3, 10), F("-2.9") == F(-29, 10), 4 + F(1, 2) == F(9, 2))

# Practice
print(F("0.8") == F(4, 5), F("-1.25") == F(-5, 4), F(7, 1) == 7, -(4 + F(2, 5)) == F(-22, 5))
print(F(-5, 6) == F(5, -6) == -F(5, 6), F(-5, -6) == F(5, 6))
C = [F("-1.5"), F(2, 3), -(2 + F(3, 4)), F("0.25"), F("-0.5")]
print(sorted(C) == [-(2 + F(3, 4)), F("-1.5"), F("-0.5"), F("0.25"), F(2, 3)])
print(F("-7.2") > F("-7.25"), F(-3, 8) > F(-1, 2), F(3, 8) == F("0.375") < F("0.5"), abs(F(-3, 8)) < abs(F(-1, 2)), F("-0.3") < F("0.03"), -(3 + F(1, 3)) < F("-3.3"))
# gold box: -5/8 < -1/2
print(F(-5, 8) < F(-1, 2))
print(abs(F("-4.6")) == F("4.6"), abs(F(-7, 9)) == F(7, 9), -abs(F("-2.05")) == F("-2.05"), abs(F("0.001")) == F("0.001"))
Fl = [F(1, 2), F("-0.6"), F(-2, 3), F("-0.06"), F(0)]
print(sorted(Fl) == [F(-2, 3), F("-0.6"), F("-0.06"), F(0), F(1, 2)])
print(abs(F("-0.45")) < abs(F("0.5")), F("0.5") > F("-0.45"))
D = [F("-12.5"), F("-9.75"), -(14 + F(1, 4))]
print(min(D) == -(14 + F(1, 4)), sorted(D) == [-(14 + F(1, 4)), F("-12.5"), F("-9.75")], [abs(x) for x in sorted(D)] == [F("14.25"), F("12.5"), F("9.75")])
