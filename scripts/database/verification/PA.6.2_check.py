"""PA.6.2 Finding a Percent of a Number — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

def pof(p, n):
    return F(str(p)) / 100 * F(str(n))

# Key idea claims
print(pof(30, 150) == 45 and F(30, 100) == F(3, 10) and F(1, 4) * 200 == 50)
# Example A
print(pof(60, 85) == 51 and F(60, 100) == F(3, 5))
# Example B
print(pof(10, 80) == 8 and pof(5, 80) == 4 and pof(35, 80) == 28 and pof(1, 350) == F("3.5") and pof(4, 350) == 14)
# Example C
print(pof(24, 198) == F("47.52") and round(float(pof(24, 198))) == 48)
# Example D
print(pof(150, 36) == 54 and pof("0.5", 600) == 3 and pof(1, 600) == 6)
# Gold/mistake box claims
print(35 * 80 == 2800 and F("3.5") * 80 == 280 and pof(20, 60) == 12)
# (a)-(h)
print(pof(25, 64) == 16)
print(pof(70, 90) == 63)
print(pof(10, 245) == F("24.5") and pof(1, 245) == F("2.45"))
print(pof(15, 60) == 9 and pof(10, 60) == 6 and pof(5, 60) == 3)
print(pof(6, 1250) == 75 and pof(1, 1250) == F("12.5"))
print(pof("0.8", 500) == 4 and pof(1, 500) == 5)
print(pof(125, 48) == 60)
print(pof(50, 2500) == 1250 and pof(48, 2550) == 1224)
