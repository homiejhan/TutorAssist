"""PA.5.5 Converting Units of Measure — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

# Key idea: 7.5 ft -> in
print(F("7.5") * 12 == 90)
# Example A
print(F("3.25") * 4 == 13 and F(42, 16) == F(21, 8) == 2 + F(5, 8) == F("2.625"))
# Example B
print(F("2.35") * 1000 == 2350 and F(480, 1000) == F("0.48") and F("1.6") * 1000 == 1600)
# Example C: 4 ft/s -> yd/min
print(F(4, 1) * F(1, 3) * 60 == 80)
# Example D: 65 km -> mi (1 mi ~ 1.61 km); 2 L -> qt (1 L ~ 1.06 qt)
print(round(65 / 1.61, 1) == 40.4 and F(2) * F("1.06") == F("2.12") and abs(40.4 * 1.61 - 65) < 0.1)
# (a) 4.5 ft -> in
print(F("4.5") * 12 == 54)
# (b) 6600 ft -> mi
print(F(6600, 5280) == F("1.25"))
# (c) 3.5 gal -> pt
print(F("3.5") * 4 * 2 == 28)
# (d) 5.8 m -> cm; 2750 g -> kg
print(F("5.8") * 100 == 580 and F(2750, 1000) == F("2.75"))
# (e) 2.5 h -> s
print(F("2.5") * 60 * 60 == 9000)
# (f) 36 mi/h -> ft/s
print(F(36 * 5280, 3600) == F("52.8") and 36 * 5280 == 190080)
# (g) 8 in -> cm; 90 kg -> lb
print(F(8) * F("2.54") == F("20.32") and F(90) * F("2.2") == 198)
# (h) 5 km -> mi
print(round(5 / 1.61, 1) == 3.1 and abs(3.1 * 1.61 - 4.99) < 0.01)
# Mistake-box claims
print(42 * 16 == 672 and F(84, 60) == F("1.4") and F("2.5") * 60 == 150)
