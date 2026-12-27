# PA.7.6 Operations with Rational Numbers — recompute from the problem statements with Fraction.
# Rules checked against Jacobs-EA Ch. 4 L. 2 p. 157 (addition) and L. 3 p. 162 (subtract = add opposite;
# product/quotient sign rules); Blakely §1.3 p. 18 (order of operations incl. | | and fraction bar).
from fractions import Fraction as F
# Example A
print(F("-3.25") + F("1.8") == F("-1.45"), F("2.6") - F("-4.15") == F("6.75"), F("-1.45") + F("-1.8") == F("-3.25"))
# Example B
print(F(-2, 3) + F(1, 4) == F(-5, 12), F(-5, 6) - F(3, 8) == F(-29, 24), F(-29, 24) == -(1 + F(5, 24)))
# Example C
print(F(-3, 4) * F(2, 9) == F(-1, 6), F(-5, 8) / F(-2, 3) == F(15, 16), F("-1.5") * F("-0.24") == F("0.36"), F("7.2") / F("-0.9") == -8)
# Example D
print(F(-1, 2) ** 2 - F(3, 4) * F(-2, 3) + 1 == F(7, 4), (F("-2.4") - F("1.2")) / F("-0.6") + abs(F("-3.5") + F("1.5")) * (-2) == 2)
# Key idea numbers
print(F("7.4") - F("-1.9") == F("9.3"))

# Practice
print(F("-7.3") + F("2.9") == F("-4.4"))
print(F(-3, 5) + F(-1, 2) == F(-11, 10))
print(F("1.75") - F("-2.5") == F("4.25"))
print(F(-1, 6) - F(2, 3) == F(-5, 6))
print(F(-2, 5) * F(-15, 8) == F(3, 4), F("-0.6") * F("3.5") == F("-2.1"))
print(F(-4, 9) / F(8, 15) == F(-5, 6), F(-4, 9) * F(15, 8) == F(-60, 72) == F(-5, 6), F("-4.2") / F("-0.07") == 60)
# watch-out: -3/4 / 9/10 = -3/4 * 10/9
print(F(-3, 4) / F(9, 10) == F(-3, 4) * F(10, 9))
print(F(-2, 3) ** 2 + F(1, 2) * F(-5, 6) == F(1, 36))
ch = [F("-1.35"), F("0.60"), F("-2.15"), F("0.50")]
print(sum(ch) == F("-2.40"), sum(ch) / 4 == F("-0.60"), F("24.80") + sum(ch) == F("22.40"))
