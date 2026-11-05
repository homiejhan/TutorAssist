"""A1.15.2 Frequency and Histograms — recompute every example result and answer-key answer."""
from fractions import Fraction as F
ok = []
def freq(data, start, width, n):
    ivs = [(start + i*width, start + i*width + width - 1) for i in range(n)]
    return ivs, [sum(1 for x in data if lo <= x <= hi) for lo, hi in ivs]
def cum(fr):
    out, t = [], 0
    for f in fr:
        t += f; out.append(t)
    return out

# Example A/B
a = [35, 42, 28, 50, 47, 33, 39, 55, 41, 30, 44, 38, 52, 46, 36, 49]
ivs, fr = freq(a, 28, 5, 6)
ok.append(("A least 28 greatest 55", (min(a), max(a)) == (28, 55)))
ok.append(("A intervals 28-32..53-57", ivs == [(28,32),(33,37),(38,42),(43,47),(48,52),(53,57)]))
ok.append(("A frequencies 2 3 4 3 3 1", fr == [2, 3, 4, 3, 3, 1]))
ok.append(("A sum 16", sum(fr) == 16 == len(a)))
ok.append(("B tallest 38-42 with 4", fr.index(max(fr)) == 2 and max(fr) == 4))
ok.append(("B 43 or more = 7", sum(fr[3:]) == 7 == sum(1 for x in a if x >= 43)))
ok.append(("B listed values >= 43", sorted([47, 50, 55, 44, 52, 46, 49]) == sorted(x for x in a if x >= 43)))

# Example C
c = [12, 25, 31, 8, 19, 22, 27, 35, 14, 20, 29, 33, 17, 23, 26, 38, 11, 24, 30, 21]
ivs, fr = freq(c, 1, 10, 4)
ok.append(("C intervals 1-10..31-40", ivs == [(1,10),(11,20),(21,30),(31,40)]))
ok.append(("C frequencies 1 6 9 4", fr == [1, 6, 9, 4]))
ok.append(("C cumulative 1 7 16 20", cum(fr) == [1, 7, 16, 20]))
ok.append(("C 20 or fewer = 7", sum(1 for x in c if x <= 20) == 7))
ok.append(("C more than 30 = 4", sum(1 for x in c if x > 30) == 4 and sorted(x for x in c if x > 30) == [31, 33, 35, 38]))

# Example D
d = [5, 12, 9, 4]
ok.append(("D total 30", sum(d) == 30))
ok.append(("D 12 or older 13, ~43%", d[2] + d[3] == 13 and abs(13/30 - 0.433) < 0.001 and round(13/30*100) == 43))
ok.append(("D check 13 + 17 = 30", 13 + (d[0] + d[1]) == 30))
# 'exactly 10 cannot be determined' — checked against Holt-A1 §10-2 p. 696 (histogram shows frequency of intervals, not values)

# Practice (a)/(b)
r = [22, 25, 31, 27, 24, 29, 33, 26, 28, 30, 23, 35, 27, 32, 26]
ivs, fr = freq(r, 22, 4, 4)
ok.append(("(a) least 22 greatest 35", (min(r), max(r)) == (22, 35)))
ok.append(("(a) intervals 22-25..34-37", ivs == [(22,25),(26,29),(30,33),(34,37)]))
ok.append(("(a) frequencies 4 6 4 1 sum 15", fr == [4, 6, 4, 1] and sum(fr) == 15))
ok.append(("(a) listed members", sorted([22,25,24,23]) == sorted(x for x in r if 22<=x<=25) and sorted([27,29,26,28,27,26]) == sorted(x for x in r if 26<=x<=29) and sorted([31,33,30,32]) == sorted(x for x in r if 30<=x<=33) and [35] == [x for x in r if 34<=x<=37]))
ok.append(("(b) most runners 26-29 (6)", fr.index(max(fr)) == 1 and max(fr) == 6))

# (c)
fc = [3, 8, 11, 6, 2]
ok.append(("(c) cumulative 3 11 22 28 30", cum(fc) == [3, 11, 22, 28, 30]))
ok.append(("(c) 29 or fewer 22; 30 or more 8", cum(fc)[2] == 22 and 30 - 22 == 8 == fc[3] + fc[4]))

# (d)
fd = [14, 12, 8, 6]
ok.append(("(d) total 40", sum(fd) == 40))
ok.append(("(d)(i) 6 or more 14", fd[2] + fd[3] == 14))
ok.append(("(d)(ii) 14/40 = 35%", F(14, 40) == F(35, 100)))

# (e)
rng = 58 - 3
ok.append(("(e) range 55, 55/6 ~ 9.2 -> width 10", rng == 55 and abs(55/6 - 9.17) < 0.01))
ivs = [(10*i, 10*i + 9) for i in range(6)]
ok.append(("(e) six intervals 0-9..50-59 cover 3..58", ivs[0][0] <= 3 and ivs[-1][1] >= 58 and len(ivs) == 6 and ivs[-1] == (50, 59)))

# (f) checked against Holt-A1 §10-2 p. 696 ('equal intervals'; intervals listed as 68-70, 71-73 ... non-overlapping)
ivs = [(60,69),(70,79),(80,89),(90,99)]
ok.append(("(f) rewritten intervals equal width 10, no overlap, cover 61-98", all(hi-lo == 9 for lo,hi in ivs) and all(ivs[i][1]+1 == ivs[i+1][0] for i in range(3)) and ivs[0][0] <= 61 and ivs[-1][1] >= 98))

# (g)
cf = [4, 9, 17, 24, 25]
fr = [cf[0]] + [cf[i] - cf[i-1] for i in range(1, 5)]
ok.append(("(g) frequencies 4 5 8 7 1", fr == [4, 5, 8, 7, 1] and sum(fr) == 25))
ok.append(("(g) 70 or higher 16", 25 - cf[1] == 16 == sum(fr[2:])))

# (h)
leaves = {2: 3, 3: 7, 4: 5, 5: 1}
ok.append(("(h) intervals 20-29..50-59 heights 3 7 5 1 sum 16", [(10*s, 10*s+9) for s in leaves] == [(20,29),(30,39),(40,49),(50,59)] and list(leaves.values()) == [3,7,5,1] and sum(leaves.values()) == 16))

for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
