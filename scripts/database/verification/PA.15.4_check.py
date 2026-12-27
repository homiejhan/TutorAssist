#!/usr/bin/env python3
"""PA.15.4 Simple probability — recompute every probability by counting the sample space."""
from fractions import Fraction as F


def P(event, space):
    return F(sum(1 for o in space if event(o)), len(space))


cube = [1, 2, 3, 4, 5, 6]
# Example A
print("A 5", P(lambda o: o == 5, cube) == F(1, 6), round(1 / 6, 3) == 0.167)
print("A odd", P(lambda o: o % 2 == 1, cube) == F(1, 2))
print("A >2", P(lambda o: o > 2, cube) == F(2, 3), round(2 / 3 * 100, 1) == 66.7)
print("A complement", P(lambda o: o > 2, cube) + P(lambda o: o <= 2, cube) == 1)
# Example B
bag = ["r"] * 3 + ["b"] * 5 + ["g"] * 2
print("B", P(lambda o: o == "b", bag) == F(1, 2), P(lambda o: o in "rg", bag) == F(1, 2),
      P(lambda o: o == "y", bag) == 0, 1 - P(lambda o: o == "g", bag) == F(4, 5) == P(lambda o: o != "g", bag))
# Example C
spin = list(range(1, 9))
print("C", P(lambda o: o % 3 == 0, spin) == F(1, 4), P(lambda o: o < 9, spin) == 1,
      1 - F(1, 4) == P(lambda o: o % 3 != 0, spin) == F(3, 4))
# Example D
print("D", 1 - F("0.25") - F("0.35") - F("0.15") == F("0.25"), 100 - 35 == 65)
# Practice
word = list("PROBABILITY")
print("(a)", len(word) == 11, P(lambda o: o == "B", word) == F(2, 11), P(lambda o: o in "AEIOU", word) == F(4, 11),
      P(lambda o: o == "Z", word) == 0)
print("(b)", P(lambda o: o in (2, 3, 5), cube) == F(1, 2), P(lambda o: o < 7, cube) == 1, P(lambda o: o == 7, cube) == 0)
bag2 = ["r"] * 4 + ["w"] * 6 + ["k"] * 10
print("(c)", len(bag2) == 20, P(lambda o: o == "w", bag2) == F(3, 10) and F(3, 10) * 100 == 30,
      P(lambda o: o != "k", bag2) == F(1, 2))
bag3 = ["r"] * 9 + ["b"]
print("(d)", P(lambda o: o < 9, spin) == 1, P(lambda o: o == 6, cube) == F(1, 6) < F(1, 2),
      F(1, 2) == F(1, 2), P(lambda o: o == "r", bag3) == F(9, 10) > F(1, 2), P(lambda o: o == "p", bag3) == 0)
# likelihood words checked against Holt-A1 §10-5 p. 728 scale: 0 impossible, 1/2 as likely as not, 1 certain
print("(e)", 1 - F("0.45") == F("0.55"), 1 - F(3, 8) == F(5, 8))
print("(f)", 100 - (30 + 45 + 10) == 15)
print("(g)", [x for x in [F("0.7"), F(5, 4), F(0), F(110, 100), F(1, 2)] if not 0 <= x <= 1] == [F(5, 4), F(11, 10)])
print("(h)", F(10, 250) == F(1, 25) == F("0.04") and F(1, 25) * 100 == 4, F(1, 10) * 250 == 25, F(25, 250) == F(1, 10))
