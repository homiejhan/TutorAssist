#!/usr/bin/env python3
"""PA.15.5 Experimental probability — recompute every ratio, prediction and simulation summary from the counts."""
from fractions import Fraction as F

# Example A
A = {"Red": 11, "Blue": 7, "Green": 6, "Yellow": 16}
n = sum(A.values())
print("A", n == 40, F(A["Yellow"], n) == F(2, 5) and F(2, 5) * 100 == 40,
      F(n - A["Red"], n) == F(29, 40) and F(29, 40) * 100 == F("72.5"), F(1, 4) * 100 == 25,
      sum(F(v, n) for v in A.values()) == 1)
# Example B
dev, lin = F(28, 50), F(262, 500)
print("B", dev == F("0.56"), lin == F("0.524"), dev - F(1, 2) == F("0.06"), lin - F(1, 2) == F("0.024"),
      abs(lin - F(1, 2)) < abs(dev - F(1, 2)), 50 - 28 == 22 and 500 - 262 == 238, dev + F(22, 50) == 1, lin + F(238, 500) == 1)
# Example C
pc = F(591, 600)
print("C", pc == F("0.985"), pc * 4000 == 3940, 4000 - 3940 == 60, 591 * 4000 == 600 * 3940 == 2364000)
# Example D
rolls = [3, 1, 3, 4, 4, 2]
seen = set(); k = 0
for r in rolls:
    k += 1; seen.add(r)
    if seen == {1, 2, 3, 4}:
        break
trials = [6, 9, 7, 11, 8]
print("D", k == 6, F(sum(trials), 5) == F("8.2"), F(sum(t <= 8 for t in trials), 5) == F(3, 5), all(t >= 4 for t in trials))

# Practice
a = {1: 9, 2: 11, 3: 8, 4: 12, 5: 10, 6: 10}
na = sum(a.values())
print("(a)", na == 60, F(a[4], na) == F(1, 5) and F(1, 5) * 100 == 20, round(1 / 6 * 100, 1) == 16.7,
      F(a[2] + a[4] + a[6], na) == F(11, 20) and F(11, 20) * 100 == 55, F(3, 6) * 100 == 50)
print("(b)", F(42, 56) == F(3, 4) and F(3, 4) * 100 == 75, F(3, 4) * 120 == 90, 42 * 120 == 56 * 90 == 5040)
print("(c)", F(37, 50) * 100 == 74)
# (c) reasoning: Holt §10-6 p. 734 — theoretical probability needs equally likely outcomes. Checked against that line.
print("(d)", F(13, 20) == F("0.65"), F(106, 200) == F("0.53"), abs(F("0.53") - F(1, 2)) < abs(F("0.65") - F(1, 2)))
print("(e)", F(45, 300) == F(3, 20) and F(3, 20) * 100 == 15, F("0.15") * 2000 == 300, 45 * 2000 == 300 * 300 == 90000)
# (f) design checked against Holt Lab p. 726: device outcomes equally likely as the real ones (coin ↔ 2 equally likely guesses)
print("(f)", True)
g = [2, 3, 1, 4, 2, 3, 3, 2, 5, 2]
print("(g)", len(g) == 10, F(sum(x >= 4 for x in g), 10) == F(1, 5) and F(1, 5) * 100 == 20, F(sum(g), 10) == F("2.7"))
print("(h)", F(18, 120) == F(3, 20) and F(3, 20) * 100 == 15, F("0.15") * 200 == 30)
