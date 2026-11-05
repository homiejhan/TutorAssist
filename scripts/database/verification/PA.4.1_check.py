#!/usr/bin/env python3
"""PA.4.1 — recompute every example result and answer-key answer from the problem statement.
Rounding uses ROUND_HALF_UP, which is Jacobs's 'farther from zero' convention for positive numbers."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F

def rnd(x, places):
    q = D(1).scaleb(-places)  # 10**-places
    return D(x).quantize(q, rounding=ROUND_HALF_UP)

# Key idea / vocab claims: 3.142857 -> 3.1 ; 2.397 -> 2.40 ; 0.5 = 0.50 ; 0.8 > 0.75
print(rnd("3.142857", 1) == D("3.1") and rnd("2.397", 2) == D("2.40") and D("0.5") == D("0.500") and D("0.8") > D("0.75"))
# Example A: 12.306 -> 6 in thousandths (digit index 3 after point); expanded form; 0.0045 = 45/10000
print(str(D("12.306")).split(".")[1][2] == "6" and 10 + 2 + F(3, 10) + F(6, 1000) == F(12306, 1000)
      and D("0.0045") == D(45) / D(10000) and F(12306, 1000) == 12 + F(306, 1000))
# Example B: order 0.56, 0.506, 0.6, 0.565
L = [D("0.56"), D("0.506"), D("0.6"), D("0.565")]
print(sorted(L) == [D("0.506"), D("0.56"), D("0.565"), D("0.6")] and sorted([560, 506, 600, 565]) == [506, 560, 565, 600])
# Example C: 7.4851 -> 7.5, 7.49, 7.485, 7 ; past midpoint 7.45
x = "7.4851"
print(rnd(x, 1) == D("7.5") and rnd(x, 2) == D("7.49") and rnd(x, 3) == D("7.485") and rnd(x, 0) == D("7")
      and D("7.4") < D(x) < D("7.5") and D(x) > D("7.45"))
# figure: point at 8.51 on a 0..10 scale between 7.4 and 7.5 -> 7.4 + 0.1*0.851
print(D("7.4") + D("0.1") * D("0.851") == D(x))
# Example D: 3.25 -> 3.3 ; 2.397 -> 2.40 ; 2.400 - 2.397 = 0.003
print(rnd("3.25", 1) == D("3.3") and rnd("2.397", 2) == D("2.40") and D("2.400") - D("2.397") == D("0.003"))

# (a) word forms: 0.083 = 83/1000 ; 4.019 = 4 + 19/1000  (checked against the place-value table)
print(D("0.083") == D(83) / D(1000) and D("4.019") == D(4) + D(19) / D(1000))
# (b) 6.0205 = 6 + 205/10000 ; 0.31 = 31/100
print(D("6.0205") == D(6) + D(205) / D(10000) and D("0.31") == D(31) / D(100))
# (c) 2.6471: the 7 is the third digit after the point -> thousandths, value 7/1000
print(str(D("2.6471")).split(".")[1][2] == "7" and D("2.6471") - D("2.6401") == D(7) / D(1000))
# (d) 0.47 > 0.407 ; 3.09 = 3.090 ; 0.8 > 0.79
print(D("0.47") > D("0.407") and D("3.09") == D("3.090") and D("0.8") > D("0.79"))
# (e) 2.05 < 2.055 < 2.5 < 2.505
print(sorted([D("2.05"), D("2.5"), D("2.055"), D("2.505")]) == [D("2.05"), D("2.055"), D("2.5"), D("2.505")])
# (f) 15.6349 -> 15.6, 15.63, 15.635, 16
x = "15.6349"
print(rnd(x, 1) == D("15.6") and rnd(x, 2) == D("15.63") and rnd(x, 3) == D("15.635") and rnd(x, 0) == D("16"))
# (g) 0.9975 -> 1.00 ; 4.65 -> 4.7
print(rnd("0.9975", 2) == D("1.00") and rnd("4.65", 1) == D("4.7"))
# (h) min of 28.46, 28.406, 28.5 is 28.406 ; -> 28.4
print(min([D("28.46"), D("28.406"), D("28.5")]) == D("28.406") and rnd("28.406", 1) == D("28.4"))
# watch-out: 7.449 -> 7.4 (not chain-rounded 7.5)
print(rnd("7.449", 1) == D("7.4") and rnd(rnd("7.449", 2), 1) == D("7.5"))
