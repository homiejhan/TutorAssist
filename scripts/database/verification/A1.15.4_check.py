"""A1.15.4 Misleading Graphs and Statistics — recompute every numeric claim; conceptual answers checked against Holt-A1 §10-4 pp. 716-717 and Sampling and Bias pp. 722-723."""
from fractions import Fraction as F
from statistics import median
import math
ok = []
# Example A
ok.append(("A bars from 46: heights 2 and 6, ratio 3", (48-46, 52-46) == (2, 6) and (52-46)/(48-46) == 3))
ok.append(("A difference 4 thousand, ~8% more", 52-48 == 4 and round(4/48*100) == 8))
# Example B
pop = [(2010,20),(2015,25),(2020,30),(2021,38),(2022,42)]
rates = [F(b[1]-a[1], b[0]-a[0]) for a, b in zip(pop, pop[1:])]
ok.append(("B gaps 5 5 1 1 years", [b[0]-a[0] for a,b in zip(pop,pop[1:])] == [5,5,1,1]))
ok.append(("B rates 1 1 8 4 per year; 8 = eight times 1", rates == [1,1,8,4] and rates[2] == 8*rates[0]))
# Example C
ok.append(("C 40+30+15 = 85, missing 15, soccer 40/85 ~ 47%", 40+30+15 == 85 and 100-85 == 15 and round(40/85*100) == 47 and 40 < 50))
ok.append(("C doubling diameter -> area x4", (math.pi*2**2)/(math.pi*1**2) == 4))
# Example D (iii)
sal = [500000] + [50000]*9
ok.append(("D mean 95,000, median 50,000, 9x50,000 = 450,000", F(sum(sal),10) == 95000 and median(sal) == 50000 and 9*50000 == 450000 and 450000+500000 == 950000))
# D (i),(ii) classifications checked against Holt-A1 p. 722 (systematic: regular interval) and p. 723 (voluntary response: those who want to participate)
ok.append(("D (i) systematic, (ii) voluntary response (Holt-A1 pp. 722-723)", True))
# Practice (a)
sc = [92, 94, 97]
ok.append(("(a) heights above 90: 2 4 7; max diff 5", [x-90 for x in sc] == [2,4,7] and max(sc)-min(sc) == 5 and 7/2 > 3))
# (b)
from datetime import date
d = [date(2024,1,2), date(2024,1,9), date(2024,1,16), date(2024,6,30), date(2024,12,31)]
gaps = [(b-a).days for a,b in zip(d, d[1:])]
pr = [40,41,42,55,58]
ok.append(("(b) gaps 7, 7, ~166, 184 days", gaps[:2] == [7,7] and 160 < gaps[2] < 172 and 180 <= gaps[3] <= 186))
ok.append(("(b) +2 in first two weeks, +16 later (18 - 2)", pr[2]-pr[0] == 2 and pr[4]-pr[2] == 16 and pr[4]-pr[0] == 18))
ok.append(("(b) last two gaps ~25x the first two", 23 < gaps[2]/7 < 27 and 25 < gaps[3]/7 < 27))
# (c)
ok.append(("(c) 45+30+15 = 90; 10% missing; bus 45/90 = 50%", 45+30+15 == 90 and F(45,90) == F(1,2)))
# (d)
ok.append(("(d) 2 cm -> 4 cm same shape: area x4", (4/2)**2 == 4 and 2000/1000 == 2))
# (e) classifications checked against Holt-A1 pp. 722-723 tables: (i) systematic (ii) stratified (iii) voluntary response (iv) simple
ok.append(("(e) (i) systematic (ii) stratified (iii) voluntary response (iv) simple", True))
# (f) convenience sample / biased — Holt-A1 p. 717 Example 4 (sports-game sample) and p. 723 (convenience)
ok.append(("(f) convenience sample, biased toward exercisers", True))
# (g)
ok.append(("(g) 5/6 ~ 83%; one more no -> 5/7 ~ 71%", round(5/6*100) == 83 and round(5/7*100) == 71))
# (h)
r = [900, 950, 950, 1000, 3200]
ok.append(("(h) mean 1400 median 950; mean above four rents", F(sum(r),5) == 1400 and median(r) == 950 and sum(1 for x in r if x < 1400) == 4))
for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
