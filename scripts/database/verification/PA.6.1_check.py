"""PA.6.1 Percents, Fractions, and Decimals — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F

def pct(p):  # percent (as Fraction/str) -> number
    return F(str(p)) / 100

# Key idea claims
print(pct(45) == F(9, 20) == F("0.45") and pct(6) == F("0.06") and F("0.3") == pct(30) and F("1.8") == pct(180))
print(F(3, 5) == pct(60) and F(7, 8) == F("0.875") == pct("87.5"))
print(pct("0.5") == F("0.005") == F(1, 200) and pct(150) == F("1.5") == F(3, 2))
# Benchmark table
bench = {F(1, 2): 50, F(1, 4): 25, F(3, 4): 75, F(1, 5): 20, F(1, 8): F("12.5"), F(1, 3): F(100, 3), F(2, 3): F(200, 3), F(1, 10): 10, F(1, 100): 1}
print(all(f == F(str(p)) / 100 if not isinstance(p, F) else f == p / 100 for f, p in bench.items()))
print(F(100, 3) == 33 + F(1, 3) and F(200, 3) == 66 + F(2, 3))
# Example A
print(pct(45) == F(9, 20) and pct(45) == F("0.45") and pct(6) == F(3, 50) == F("0.06"))
# Example B
print(F(7, 8) == pct("87.5") and F(3, 5) == pct(60) and F("0.07") == pct(7) and F(2, 3) == (66 + F(2, 3)) / 100)
# Example C
print(pct("0.4") == F("0.004") == F(1, 250) and pct(175) == F("1.75") == F(7, 4) == 1 + F(3, 4) and F("1.8") == pct(180))
# (a)-(f)
print(pct(35) == F(7, 20) == F("0.35"))
print(pct(8) == F(2, 25) == F("0.08"))
print(F("0.62") == pct(62) and F("0.09") == pct(9))
print(F(5, 8) == pct("62.5") and F(3, 20) == pct(15))
print(pct("0.25") == F("0.0025") == F(1, 400))
print(pct(230) == F("2.3") == F(23, 10) == 2 + F(3, 10))
# (g) order
vals = [F(2, 3), F("0.6"), pct(65), F(7, 12)]
print(sorted(vals) == [F(7, 12), F("0.6"), pct(65), F(2, 3)])
# (h)
print(F(3, 8) == pct("37.5") and F("0.4") == pct(40) and pct(40) > pct("37.5"))
# Mistake-box claims
print(F("0.5") == pct(50) and F(1, 8) == pct("12.5"))
