#!/usr/bin/env python3
"""PA.15.2 Displaying data — recompute counts, medians, modes, intervals, and shapes from the raw data."""
from collections import Counter
from fractions import Fraction as F


def median(d):
    d = sorted(d); n = len(d)
    return F(d[n // 2]) if n % 2 else F(d[n // 2 - 1] + d[n // 2], 2)


def modes(d):
    c = Counter(d); top = max(c.values())
    return sorted(k for k, v in c.items() if v == top)


def stem_leaf(d):
    rows = {}
    for v in sorted(d):
        rows.setdefault(v // 10, []).append(v % 10)
    return {k: rows.get(k, []) for k in range(min(rows), max(rows) + 1)}


def skew(counts):
    """counts in value order; 'right' if the peak is left of center and the right tail is longer."""
    peak = counts.index(max(counts))
    left, right = peak, len(counts) - 1 - peak
    if counts == counts[::-1]:
        return "symmetric"
    return "right" if right > left else "left"


# Example A
A = [2, 1, 3, 1, 0, 2, 1, 4, 2, 1, 3, 2, 1, 0, 0]
cA = Counter(A)
print("A counts", [cA[v] for v in range(5)] == [3, 5, 4, 2, 1] and len(A) == 15)
print("A mode/median/range", modes(A) == [1], median(A) == 1, max(A) - min(A) == 4)
print("A shape", skew([cA[v] for v in range(5)]) == "right")

# Example B
B = [38, 42, 27, 45, 31, 38, 50, 44, 29, 36, 41, 33, 48, 38]
print("B stem-leaf", stem_leaf(B) == {2: [7, 9], 3: [1, 3, 6, 8, 8, 8], 4: [1, 2, 4, 5, 8], 5: [0]})
print("B mode/median", modes(B) == [38], median(B) == 38, len(B) == 14)

# Example C
C = [35, 48, 52, 61, 30, 44, 57, 38, 42, 33, 65, 37, 46, 55, 31, 47, 59, 36, 40, 70]
cnt = [sum(lo <= v <= lo + 9 for v in C) for lo in range(30, 80, 10)]
print("C intervals", cnt == [7, 6, 4, 2, 1], len(C) == 20, min(C) == 30, max(C) == 70)
print("C shape", skew(cnt) == "right")
# per-interval lists quoted in the lesson
print("C lists", sorted(v for v in C if 30 <= v <= 39) == sorted([35, 30, 38, 33, 37, 31, 36]),
      sorted(v for v in C if 40 <= v <= 49) == sorted([48, 44, 42, 46, 47, 40]),
      sorted(v for v in C if 50 <= v <= 59) == sorted([52, 57, 55, 59]),
      sorted(v for v in C if 60 <= v <= 69) == [61, 65], [v for v in C if v >= 70] == [70])

# Example D
D = {"Pizza": 16, "Tacos": 10, "Salad": 6, "Pasta": 8}
print("D", sum(D.values()) == 40, max(D, key=D.get) == "Pizza", D["Pizza"] - D["Pasta"] == 8,
      F(D["Salad"], 40) == F(3, 20) and F(3, 20) * 100 == 15)

# Practice
a = [1, 0, 2, 1, 3, 1, 0, 2, 1, 5, 2, 1]
ca = Counter(a)
print("(a)", [ca[v] for v in range(6)] == [2, 5, 3, 1, 0, 1], modes(a) == [1], max(a) - min(a) == 5,
      skew([ca[v] for v in range(6)]) == "right")
b = [2, 3, 3, 4, 4, 4, 4, 5, 5, 6]  # the figure's dots: 1,2,4,2,1 above 2..6
cb = Counter(b)
print("(b)", [cb[v] for v in range(2, 7)] == [1, 2, 4, 2, 1], len(b) == 10, median(b) == 4,
      skew([cb[v] for v in range(2, 7)]) == "symmetric")
c = [23, 31, 17, 28, 35, 22, 19, 30, 27, 23, 41, 36]
print("(c)", stem_leaf(c) == {1: [7, 9], 2: [2, 3, 3, 7, 8], 3: [0, 1, 5, 6], 4: [1]}, len(c) == 12)
d = [16, 18, 20, 21, 21, 21, 25, 29, 32, 34, 47]  # read from the plot in the question
print("(d)", len(d) == 11, max(d) == 47, modes(d) == [21], median(d) == 21)
e = [9, 12, 18, 21, 8, 14, 17, 27, 11, 16, 13, 22, 10, 19, 30, 12]
ce = [sum(lo <= v <= lo + 4 for v in e) for lo in range(5, 35, 5)]
print("(e)", ce == [2, 6, 4, 2, 1, 1], len(e) == 16,
      sorted(v for v in e if 10 <= v <= 14) == sorted([12, 14, 11, 13, 10, 12]),
      sorted(v for v in e if 15 <= v <= 19) == sorted([18, 17, 16, 19]))
print("(f)", skew(ce) == "right")
# (g) conceptual: categories → bar graph (Holt §10-1 p. 686); keep every value → stem-and-leaf (Holt §10-2 p. 695,
# "allows you to see each data value"); many values → histogram (intervals, Holt p. 696). Checked against those pages.
print("(g)", True)
print("(h)", F(sum(v < 15 for v in e), len(e)) == F(1, 2), max(e) == 30)
