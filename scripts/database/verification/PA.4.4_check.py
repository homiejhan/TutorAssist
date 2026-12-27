#!/usr/bin/env python3
"""PA.4.4 — recompute every example result and answer-key answer from the problem statement."""
from decimal import Decimal as D, ROUND_HALF_UP, getcontext
from fractions import Fraction as F
getcontext().prec = 30

def rnd(x, places):
    return D(x).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)

# Key idea: 5/12 = 0.416... -> 0.42 ; 3.42/0.6 = 34.2/6
print(rnd(D(5) / D(12), 2) == D("0.42") and str(D(5) / D(12)).startswith("0.416") and D("3.42") / D("0.6") == D("34.2") / 6)
# Example A: 9.36 / 4 = 2.34
print(D("9.36") / 4 == D("2.34") and D("2.34") * 4 == D("9.36"))
# Example B: 7.5 / 6 = 1.25
print(D("7.5") / 6 == D("1.25") and D("1.25") * 6 == D("7.50"))
# Example C: 3.42 / 0.6 = 5.7 ; 5.7 > 3.42
print(D("3.42") / D("0.6") == D("5.7") and D("5.7") * D("0.6") == D("3.42") and D("5.7") > D("3.42"))
# Example D: 5.3 / 0.9 = 5.888... -> 5.89 ; 5.89 * 0.9 = 5.301
q = D("5.3") / D("0.9")
print(str(q).startswith("5.8888") and rnd(q, 2) == D("5.89") and D("5.89") * D("0.9") == D("5.301") and F(53, 9) == F("5.3") / F("0.9"))

# (a) 1.2
print(D("8.4") / 7 == D("1.2"))
# (b) 8.24 / 8 = 1.03 ; watch-out 6.12 / 6 = 1.02
print(D("8.24") / 8 == D("1.03") and D("1.03") * 8 == D("8.24") and D("6.12") / 6 == D("1.02"))
# (c) 1.275
print(D("5.1") / 4 == D("1.275") and D("1.275") * 4 == D("5.100"))
# (d) 12
print(D("9.6") / D("0.8") == 12 and D(96) / 8 == 12)
# (e) 3.8
print(D("0.456") / D("0.12") == D("3.8") and D("45.6") / 12 == D("3.8") and D("3.8") * D("0.12") == D("0.456"))
# (f) 960
print(D("14.4") / D("0.015") == 960 and D(14400) / 15 == 960 and 960 * D("0.015") == D("14.4"))
# (g) 7 / 0.9 = 7.777... -> 7.78 ; 7.78 * 0.9 = 7.002
q = D(7) / D("0.9")
print(str(q).startswith("7.7777") and rnd(q, 2) == D("7.78") and D("7.78") * D("0.9") == D("7.002"))
# (h) 17.85 / 2.5 = 7.14
print(D("17.85") / D("2.5") == D("7.14") and D("178.5") / 25 == D("7.14") and D("7.14") * D("2.5") == D("17.85"))
# watch-out: 3.42/6 = 0.57 (wrong path) ; 7.5/6 != 1.2
print(D("3.42") / 6 == D("0.57") and D("7.5") / 6 != D("1.2"))
