"""PA.6.4 Percent of Change — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

def pchange(orig, new):
    orig, new = F(str(orig)), F(str(new))
    return (new - orig) / orig * 100   # positive = increase, negative = decrease

# Holt glossary example and gold box
print(pchange(8, 12) == 50 and pchange(80, 100) == 25 and pchange(100, 80) == -20)
# Example A
print(pchange(800, 860) == F("7.5") and F(800) * F("1.075") == 860)
# Example B
print(pchange(48, 36) == -25)
# Example C
print(F(2400) * F("1.15") == 2760 and F("0.15") * 2400 == 360 and F(64) * F("0.65") == F("41.60") and pchange(64, "41.60") == -35)
# Example D (percent error: |est - actual| / actual)
print(abs(F(32) - 40) / 40 * 100 == 20)
# Mistake-box claims
print(round(float(F(60, 860)) * 100, 1) == 7.0 and F(100) * F("1.25") * F("0.75") == F("93.75") and F(125) * F("0.8") == 100)
# (a)-(h)
print(pchange(50, 62) == 24)
print(pchange(120, 90) == -25)
print(pchange(18, "22.50") == 25)
print(F(1600) * F("1.125") == 1800 and F("0.125") * 1600 == 200)
print(F(250) * F("0.64") == 160 and F("0.36") * 250 == 90)
print(pchange("3.2", "2.8") == F("-12.5"))
print(abs(F(150) - 125) / 125 * 100 == 20)
print(pchange(8000, 10000) == 25 and F(2000, 10000) == F("0.2"))
