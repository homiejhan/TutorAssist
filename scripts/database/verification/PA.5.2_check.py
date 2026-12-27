"""PA.5.2 Rates and Unit Rates — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

# Example A: 5 lb for $6.40 vs 8 lb for $9.92
a1, a2 = F("6.40") / 5, F("9.92") / 8
print(a1 == F("1.28") and a2 == F("1.24") and a2 < a1)
# Example B: 2 1/4 mi in 3/4 h
print((F(9, 4) / F(3, 4)) == 3)
# Example C: 72 mi/h, 2.5 h -> 180 mi; 234 mi -> 3.25 h = 3 h 15 min
print(72 * F("2.5") == 180 and F(234, 72) == F("3.25") and F("0.25") * 60 == 15)
# Example D: 21 mi in 84 min -> 15 mi/h
print(F(84, 60) == F("1.4") and 21 / F(84, 60) == 15)
# (a) 12 oz for $3.84
print(F("3.84") / 12 == F("0.32"))
# (b) 3 for 4.35 vs 5 for 7.00
print(F("4.35") / 3 == F("1.45") and F("7.00") / 5 == F("1.40") and F("1.40") < F("1.45"))
# (c) 5/6 mi in 1/3 h
print(F(5, 6) / F(1, 3) == F(5, 2))
# (d) 2 1/2 gal in 2/3 min
print(F(5, 2) / F(2, 3) == F(15, 4) and F(15, 4) == F("3.75"))
# (e) 64 mi/h for 3.5 h
print(64 * F("3.5") == 224)
# (f) 1650 mi at 550 mi/h
print(F(1650, 550) == 3)
# (g) 9 mi in 2 h 15 min
print(F(9) / (2 + F(15, 60)) == 4)
# (h) 24 for 5.76 vs 18 for 4.14
ua, ub = F("5.76") / 24, F("4.14") / 18
print(ua == F("0.24") and ub == F("0.23") and ua - ub == F("0.01"))
