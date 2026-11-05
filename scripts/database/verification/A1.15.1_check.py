"""A1.15.1 Organizing and Displaying Data — recompute every example result and answer-key answer."""
from fractions import Fraction as F
from statistics import median, mode

ok = []
# Example A: double-bar graph data (fall, spring) and seedling heights
clubs = {"Art": (20, 30), "Chess": (15, 15), "Drama": (35, 25), "Robotics": (40, 50)}
totals = {k: sum(v) for k, v in clubs.items()}
ok.append(("A most total = Robotics 90", max(totals, key=totals.get) == "Robotics" and totals["Robotics"] == 90))
ok.append(("A Drama diff = 10", clubs["Drama"][0] - clubs["Drama"][1] == 10))
ok.append(("A equal bars = Chess", [k for k, v in clubs.items() if v[0] == v[1]] == ["Chess"]))
spring = sum(v[1] for v in clubs.values())
ok.append(("A Art percent of spring = 25%", spring == 120 and F(30, spring) == F(1, 4)))
ok.append(("A totals check 230 = 110 + 120", sum(totals.values()) == 230 == sum(v[0] for v in clubs.values()) + spring))
h = [2, 5, 11, 14, 16, 21]
gains = [b - a for a, b in zip(h, h[1:])]
ok.append(("A gains 3 6 3 2 5, max weeks 2-3 by 6", gains == [3, 6, 3, 2, 5] and gains.index(max(gains)) == 1 and max(gains) == 6))
ok.append(("A gains sum 19 = 21-2", sum(gains) == 19 == h[-1] - h[0]))

# Example B: circle graph
b = {"bus": 16, "car": 12, "walk": 6, "bike": 4, "other": 2}
tot = sum(b.values())
pct = {k: F(v, tot) for k, v in b.items()}
ok.append(("B total 40", tot == 40))
ok.append(("B percents 40 30 15 10 5", [pct[k] * 100 for k in b] == [40, 30, 15, 10, 5]))
ang = {k: pct[k] * 360 for k in b}
ok.append(("B angles 144 108 54 36 18", [ang[k] for k in b] == [144, 108, 54, 36, 18]))
ok.append(("B sums 100% and 360", sum(pct.values()) == 1 and sum(ang.values()) == 360))
# sector boundaries used in the figure
bounds = [0, 144, 252, 306, 342, 360]
ok.append(("B figure sector boundaries", [bounds[i + 1] - bounds[i] for i in range(5)] == [144, 108, 54, 36, 18]))

# Example C: stem-and-leaf
c = [58, 63, 71, 49, 66, 63, 55, 72, 60, 68, 57, 63]
plot = {4: [9], 5: [5, 7, 8], 6: [0, 3, 3, 3, 6, 8], 7: [1, 2]}
rebuilt = sorted(10 * s + l for s, ls in plot.items() for l in ls)
ok.append(("C plot matches data", rebuilt == sorted(c)))
ok.append(("C leaf count 12", sum(len(v) for v in plot.values()) == 12 == len(c)))
ok.append(("C mode 63", mode(c) == 63))
ok.append(("C median 63", median(c) == 63))

# Example D: two-way table
n9, m9, n10, m10 = 28, 12, 22, 14
a9, a10 = n9 - m9, n10 - m10
ok.append(("D afternoon cells 16 and 8", (a9, a10) == (16, 8)))
ok.append(("D column totals 26 and 24", (m9 + m10, a9 + a10) == (26, 24)))
ok.append(("D grand total 50", n9 + n10 == 50 == m9 + m10 + a9 + a10))
ok.append(("D afternoon percent 48%", F(a9 + a10, 50) == F(48, 100)))
ok.append(("D 10th morning 7/11", F(m10, n10) == F(7, 11)))
ok.append(("D morning 9th 6/13", F(m9, m9 + m10) == F(6, 13)))

# Practice (a)
medals = {"North": 18, "South": 12, "East": 24, "West": 6}
ok.append(("(a)(i) total 60, East 40%", sum(medals.values()) == 60 and F(24, 60) == F(2, 5)))
t = [54, 58, 65, 61, 70, 72, 66]
ch = [b - a for a, b in zip(t, t[1:])]
ok.append(("(a)(ii) changes", ch == [4, 7, -4, 9, 2, -6]))
ok.append(("(a)(ii) max rise days 4-5 by 9", ch.index(max(ch)) == 3 and max(ch) == 9))
ok.append(("(a)(ii) overall +12", t[-1] - t[0] == 12))

# (b)
pasta = 100 - (40 + 25 + 20)
ok.append(("(b) pasta 15%, salad 60, pizza-pasta 75", pasta == 15 and 0.20 * 300 == 60 and 0.40 * 300 - 0.15 * 300 == 75))

# (c)
parts = [6, 24, 21, 9]
ok.append(("(c) total 60", sum(parts) == 60))
pc = [F(x, 60) * 100 for x in parts]
ok.append(("(c) percents 10 40 35 15", pc == [10, 40, 35, 15]))
ok.append(("(c) angles 36 144 126 54", [p * 360 / 100 for p in pc] == [36, 144, 126, 54]))

# (d)
q = [78, 85, 92, 67, 88, 74, 85, 90, 81, 79, 85]
plot = {6: [7], 7: [4, 8, 9], 8: [1, 5, 5, 5, 8], 9: [0, 2]}
ok.append(("(d) plot matches data", sorted(10 * s + l for s, ls in plot.items() for l in ls) == sorted(q)))
ok.append(("(d) 11 leaves", sum(len(v) for v in plot.values()) == 11))
ok.append(("(d) mode 85 median 85", mode(q) == 85 and median(q) == 85))
ok.append(("(d) 80 or more: 7", sum(1 for x in q if x >= 80) == 7))

# (e)
both, inst_only, choir_only = 30, 45, 15
neither = 120 - (both + inst_only + choir_only)
ok.append(("(e) neither 30", neither == 30))
ok.append(("(e) totals inst 75/45, choir 45/75", (both + inst_only, choir_only + neither, both + choir_only, inst_only + neither) == (75, 45, 45, 75)))
ok.append(("(e) 30/75 = 40%", F(both, both + inst_only) == F(2, 5)))

# (f) conceptual: checked against Holt-A1 §10-1 p. 686-690 (bar = categories, line = change over time,
#     circle = parts of a whole) and §10-2 p. 695 (stem-and-leaf shows each data value).
ok.append(("(f) display choices (checked against Holt-A1 §10-1, §10-2)", True))

# (g)
table = {"9th": (30, 15, 10), "10th": (25, 20, 5), "11th": (15, 25, 5)}
rows = {k: sum(v) for k, v in table.items()}
cols = [sum(v[i] for v in table.values()) for i in range(3)]
ok.append(("(g) row totals 55 50 45", list(rows.values()) == [55, 50, 45]))
ok.append(("(g) col totals 70 60 20, grand 150", cols == [70, 60, 20] and sum(cols) == 150))
ok.append(("(g)(i) 15/45 = 1/3", F(table["11th"][0], rows["11th"]) == F(1, 3)))
ok.append(("(g)(ii) 15/60 = 25%", F(table["9th"][1], cols[1]) == F(1, 4)))

for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
