#!/usr/bin/env python3
"""PA.4.3 — recompute every example result and answer-key answer from the problem statement."""
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F

def places(s):
    return len(s.split(".")[1]) if "." in s else 0

# Key idea: 0.3 x 0.07 = 0.021 = 21/1000 ; 3.275 x 100 = 327.5 ; 48.6 / 1000 = 0.0486 ; gold 0.5 x 0.4 = 0.2
print(D("0.3") * D("0.07") == D("0.021") and F(3, 10) * F(7, 100) == F(21, 1000)
      and D("3.275") * 100 == D("327.5") and D("48.6") / 1000 == D("0.0486") and D("0.5") * D("0.4") == D("0.2"))
# Example A: 4.6 x 0.23 = 1.058 ; 46*23 = 1058 ; places 1+2 = 3 ; estimate 5*0.2 = 1
print(D("4.6") * D("0.23") == D("1.058") and 46 * 23 == 1058 and places("4.6") + places("0.23") == 3
      and D(5) * D("0.2") == 1 and F(46, 10) * F(23, 100) == F(1058, 1000))
# Example B: 0.05 x 0.8 = 0.04 ; 5*8 = 40 ; 3 places
print(D("0.05") * D("0.8") == D("0.04") and 5 * 8 == 40 and places("0.05") + places("0.8") == 3 and D("0.04") < D("0.05"))
# Example C
print(D("3.275") * 100 == D("327.5") and D("3.275") * 1000 == 3275 and D("48.6") / 10 == D("4.86") and D("48.6") / 1000 == D("0.0486")
      and D("327.5") / 100 == D("3.275") and D("0.0486") * 1000 == D("48.6"))
# Example D: 11.6 x 3.49 = 40.484 -> 40.48 ; 116*349 = 40484 ; estimate 12*3.5 = 42
p = D("11.6") * D("3.49")
print(p == D("40.484") and 116 * 349 == 40484 and p.quantize(D("0.01"), rounding=ROUND_HALF_UP) == D("40.48") and 12 * D("3.5") == 42)

# (a) 4.2 ; 10
print(D("7") * D("0.6") == D("4.2") and D("2.5") * 4 == 10)
# (b) 4.56
print(D("3.8") * D("1.2") == D("4.56") and 38 * 12 == 456)
# (c) 0.028
print(D("0.07") * D("0.4") == D("0.028"))
# (d) 5
print(D("6.25") * D("0.8") == 5 and 625 * 8 == 5000)
# (e) 45 ; 9030
print(D("0.45") * 100 == 45 and D("9.03") * 1000 == 9030)
# (f) 0.725 ; 0.006
print(D("72.5") / 100 == D("0.725") and D("6") / 1000 == D("0.006"))
# (g) 7.14
print(D("2.04") * D("3.5") == D("7.14") and 204 * 35 == 7140)
# (h) 8.5 x 12.40 = 105.40 ; between 96 and 108
e = D("8.5") * D("12.40")
print(e == D("105.40") and 85 * 1240 == 105400 and 96 < e < 108)
# watch-out: 0.25 x 0.4 = 0.1 ; 48.6/1000 != 48600
print(D("0.25") * D("0.4") == D("0.1") and 25 * 4 == 100 and D("48.6") / 1000 != 48600)
