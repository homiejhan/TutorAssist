#!/usr/bin/env python3
"""PA.4.2 — recompute every example result and answer-key answer from the problem statement."""
from decimal import Decimal as D

# Example A: 14.6 + 3.275 = 17.875 ; estimate 15 + 3 = 18
print(D("14.6") + D("3.275") == D("17.875") and round(D("14.6")) + round(D("3.275")) == 18)
# table digits: 14.600 / 3.275 / 17.875
print(D("14.600") + D("3.275") == D("17.875"))
# Example B: 20 - 7.48 = 12.52
print(D("20") - D("7.48") == D("12.52") and D("12.52") + D("7.48") == D("20.00"))
# Example C: 43.29 + 8.75 + 12.50 = 64.54 ; 70 - 64.54 = 5.46 ; estimate 65 -> about 5
tot = D("43.29") + D("8.75") + D("12.50")
print(tot == D("64.54") and D("70.00") - tot == D("5.46") and 43 + 9 + 13 == 65 and 70 - 65 == 5)
# Example D: 6.03 - 2.875 = 3.155
print(D("6.03") - D("2.875") == D("3.155") and D("3.155") + D("2.875") == D("6.030"))

# (a) 9.08
print(D("5.68") + D("3.4") == D("9.08"))
# (b) 17.705
print(D("0.725") + D("12.9") + D("4.08") == D("17.705"))
# (c) 4.73
print(D("9.3") - D("4.57") == D("4.73"))
# (d) 6.935
print(D("15") - D("8.065") == D("6.935"))
# (e) 24.29
print(D("42.19") - D("17.9") == D("24.29"))
# (f) estimate 39 + 61 = 100 ; exact 100.12
print(round(D("38.72")) + round(D("61.4")) == 100 and D("38.72") + D("61.4") == D("100.12"))
# (g) 25 - (12.49 + 6.98) = 5.53
print(D("12.49") + D("6.98") == D("19.47") and D("25") - D("19.47") == D("5.53"))
# (h) 1.25 + 0.875 + 1.3 = 3.425 ; 5 - 3.425 = 1.575
s = D("1.25") + D("0.875") + D("1.3")
print(s == D("3.425") and D("5") - s == D("1.575"))
