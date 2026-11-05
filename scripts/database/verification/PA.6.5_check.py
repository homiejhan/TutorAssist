"""PA.6.5 Discounts, Markups, Sales Tax, and Tips — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F
from decimal import Decimal, ROUND_HALF_UP

def cents(x):  # round a Fraction to the nearest cent
    return Decimal(x.numerator) / Decimal(x.denominator)
def rc(x):
    return cents(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
def pct(p):
    return F(str(p)) / 100

# Holt example and key-idea claims
print(F(8 - 6, 8) == pct(25) and (1 - pct(25)) * (1 - pct(10)) == F("0.675") and 1 - F("0.675") == pct("32.5"))
print(F(42) / (1 - pct(30)) == 60 and (1 - pct(20)) * (1 - pct(10)) == F("0.72"))
# Example A: $48, 35% off
print(pct(35) * 48 == F("16.80") and 48 - pct(35) * 48 == F("31.20") and 48 * (1 - pct(35)) == F("31.20"))
# Example B: $180 cost, 45% markup
print(pct(45) * 180 == 81 and 180 + 81 == 261 and 180 * (1 + pct(45)) == 261)
# Example C: $52.40 bill, 8.25% tax, 20% tip
bill = F("52.40"); tax = pct("8.25") * bill; tip = pct(20) * bill
print(rc(tax) == Decimal("4.32") and tip == F("10.48") and rc(bill + rc(tax).as_integer_ratio()[0] / F(rc(tax).as_integer_ratio()[1]) + tip) == Decimal("67.20"))
print(rc(bill * (1 + pct("28.25"))) == Decimal("67.20"))
# Example D: 4% of 12500; $120 at 25% then 10% off
print(pct(4) * 12500 == 500 and 120 * (1 - pct(25)) == 90 and 90 * (1 - pct(10)) == 81 and F(120 - 81, 120) == pct("32.5"))
# Mistake-box claims
print(48 - 35 == 13 and F(48) * F("0.65") * F("1.08") == F(48) * F("1.08") * F("0.65") and F(42) * F("1.30") == F("54.60"))
# (a)-(h)
print(pct(25) * 64 == 16 and 64 - 16 == 48)
print(pct(60) * 36 == F("21.60") and 36 + F("21.60") == F("57.60"))
print(rc(pct(18) * F("18.50")) == Decimal("3.33") and F("18.50") + F("3.33") == F("21.83"))
print(pct("8.25") * 249 == F("20.5425") and rc(pct("8.25") * 249) == Decimal("20.54") and 249 + F("20.54") == F("269.54"))
print(pct(6) * 8400 == 504)
p = 80 * (1 - pct(30)) * (1 - pct(15))
print(p == F("47.60") and F(80 - p) / 80 == pct("40.5") and 80 * (1 - pct(30)) == 56)
print(F(42) / (1 - pct(30)) == 60)
c1 = 90 * (1 - pct(40)) * (1 + pct(8)); c2 = 75 * (1 - pct(20)) * (1 + pct(8))
print(c1 == F("58.32") and c2 == F("64.80") and c2 - c1 == F("6.48"))
