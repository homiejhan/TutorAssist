"""PA.5.4 Scale Drawings and Maps — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

# Jacobs scale example: 2/50 = 8/200 = 1/25
print(F(2, 50) == F(8, 200) == F(1, 25))
# Example A: 1 in : 12 mi, 3.75 in
print(F("3.75") * 12 == 45)
# Example B: 1/4 in : 1 ft, 18 ft by 13 ft
print(18 * F(1, 4) == F("4.5") and 13 * F(1, 4) == F("3.25"))
# Example C: 1:24, 15 ft -> inches
print(F(15 * 12, 24) == F("7.5"))
# Example D: 24 m by 15 m at 1 cm : 3 m; scale factor 1/300
print(F(24, 3) == 8 and F(15, 3) == 5 and F(1, 300) == F(1, 3 * 100))
# (a) 1 in : 20 mi, 2.5 in
print(F("2.5") * 20 == 50)
# (b) 1 cm : 4 km, 18 km
print(F(18, 4) == F("4.5"))
# (c) 1/2 in : 1 ft, 22 ft
print(22 * F(1, 2) == 11)
# (d) 1:48, 36 ft -> in
print(F(36 * 12, 48) == 9)
# (e) 5:1, drawing 4.5 cm -> actual mm
print(F("4.5") / 5 == F("0.9") and F("0.9") * 10 == 9)
# (f) 2 in : 5 ft
print(F(2, 5 * 12) == F(1, 30))
# (g) 15 in : 180 ft
print(F(180, 15) == 12 and F(1, 12 * 12) == F(1, 144))
# (h) 30 m by 12 m at 1 cm : 6 m
print(F(30, 6) == 5 and F(12, 6) == 2 and F(1, 6 * 100) == F(1, 600))
# Mistake-box claim: 2 in : 5 ft = 1/30
print(F(2, 60) == F(1, 30))
# Gold-box claim: 1 in : 5 ft = 1/60
print(F(1, 5 * 12) == F(1, 60))
