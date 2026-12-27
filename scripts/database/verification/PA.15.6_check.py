#!/usr/bin/env python3
"""PA.15.6 Compound events — rebuild every sample space by brute force and recount."""
from fractions import Fraction as F
from itertools import product

coin = "HT"; cube = range(1, 7)
# Example A
A = ["".join(p) for p in product(coin, repeat=2)]
print("A", A == ["HH", "HT", "TH", "TT"], F(sum(o.count("H") == 1 for o in A), len(A)) == F(1, 2),
      F(1, 4) + F(1, 2) + F(1, 4) == 1)
# Example B
B = list(product(cube, cube))
sums = [a + b for a, b in B]
print("B", len(B) == 36, F(sums.count(7), 36) == F(1, 6), F(sums.count(8), 36) == F(5, 36),
      F(sum(a == b for a, b in B), 36) == F(1, 6), [sums.count(s) for s in range(2, 13)] == [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1])
print("B cells", sorted(p for p in B if sum(p) == 8) == [(2, 6), (3, 5), (4, 4), (5, 3), (6, 2)])
# Example C
print("C", 3 * 4 * 2 == 24, len(list(product(range(10), repeat=4))) == 10000, F(1, 10000) == F(1, 10 ** 4))
# Example D
D = [f"{n}{c}" for n in (1, 2, 3) for c in coin]
print("D", D == ["1H", "1T", "2H", "2T", "3H", "3T"], F(sum(o in ("1H", "3H") for o in D), 6) == F(1, 3), F(2, 3) * F(1, 2) == F(1, 3))

# Practice
a = [(b, f) for b in ("white", "wheat") for f in ("turkey", "ham", "veggie")]
print("(a)", len(a) == 6 == 2 * 3)
print("(b)", 5 * 3 * 2 == 30)
c = ["".join(p) for p in product(coin, repeat=3)]
print("(c)", c == ["HHH", "HHT", "HTH", "HTT", "THH", "THT", "TTH", "TTT"],
      F(sum(o in ("HHH", "TTT") for o in c), 8) == F(1, 4), F(sum(o.count("H") == 2 for o in c), 8) == F(3, 8))
print("(d)", F(sums.count(5), 36) == F(1, 9), sorted(p for p in B if sum(p) == 5) == [(1, 4), (2, 3), (3, 2), (4, 1)],
      F(sum(s > 9 for s in sums), 36) == F(1, 6), sorted(p for p in B if sum(p) > 9) == [(4, 6), (5, 5), (5, 6), (6, 4), (6, 5), (6, 6)])
e = [(l, n) for l in "ABCD" for n in cube]
print("(e)", len(e) == 24, F(sum(o == ("A", 6) for o in e), 24) == F(1, 24),
      F(sum(l == "A" and n % 2 == 0 for l, n in e), 24) == F(1, 8), F(1, 4) * F(3, 6) == F(3, 24))
print("(f)", 10 ** 3 == 1000, F(1, 1000) == F(1, 10 ** 3), F(1, 100) == F(1, 10 ** 2))
print("(g)", 2 ** 4 == 16 > 6 * 2 == 12, F(sum(o == "HH" for o in A), 4) == F(1, 4))
# (g)(ii) reasoning: the counting formula needs equally likely outcomes (Holt §10-6 p. 734); HT and TH are distinct
# outcomes in Holt's §10-7 tree (p. 741). Checked against those pages.
h = [(n, c_) for n in cube for c_ in coin]
print("(h)", len(h) == 12, F(sum(n in (5, 6) and c_ == "H" for n, c_ in h), 12) == F(1, 6), F(2, 6) * F(1, 2) == F(1, 6), F(1, 6) * 60 == 10)
