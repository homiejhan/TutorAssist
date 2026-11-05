"""A1.15.3 Data Distributions — recompute every example result and answer-key answer."""
from fractions import Fraction as F
from statistics import mean, median, multimode
import math
ok = []

def quartiles(data):
    """Holt-A1 §10-3 rule: Q1/Q3 are medians of the lower/upper halves; the median is left out when n is odd."""
    d = sorted(data); n = len(d)
    lo = d[: n // 2]; hi = d[(n + 1) // 2 :]
    return min(d), F(median(lo)), F(median(d)), F(median(hi)), max(d)

def sd(data):  # Foerster-AT §12-9: divide by n - 1
    m = F(sum(data), len(data))
    return math.sqrt(sum((F(x) - m) ** 2 for x in data) / (len(data) - 1)), m

# Example A
a = [12, 15, 13, 41, 14, 13, 11]
ok.append(("A sorted and outlier 41", sorted(a) == [11,12,13,13,14,15,41] and max(a) == 41))
ok.append(("A with: mean 17 median 13 mode 13 range 30", (F(sum(a),7), median(a), multimode(a), max(a)-min(a)) == (17, 13, [13], 30)))
b = [x for x in a if x != 41]
ok.append(("A without: mean 13 median 13 mode 13 range 4", (F(sum(b),6), median(b), multimode(b), max(b)-min(b)) == (13, 13, [13], 4)))
ok.append(("A effect +4 mean, +26 range", 17 - 13 == 4 and 30 - 4 == 26 and 119 - 78 == 41))

# Example B
p = [82, 85, 85, 59, 88, 87]
ok.append(("B sorted", sorted(p) == [59,82,85,85,87,88]))
ok.append(("B mean 81 median 85 mode 85", (F(sum(p),6), median(p), multimode(p)) == (81, 85, [85])))
ok.append(("B mean below five of six scores", sum(1 for x in p if x > 81) == 5))

# Example C
c = [18, 25, 30, 21, 27, 40, 21, 30, 19, 35, 24, 28, 26]
ok.append(("C sorted", sorted(c) == [18,19,21,21,24,25,26,27,28,30,30,35,40]))
ok.append(("C five numbers 18 21 26 30 40", quartiles(c) == (18, 21, 26, 30, 40)))
ok.append(("C IQR 9", quartiles(c)[3] - quartiles(c)[1] == 9))
ok.append(("C six below and six above median", sum(1 for x in c if x < 26) == 6 == sum(1 for x in c if x > 26)))
# figure: scale 0.5, lo 15 -> box from (21-15)*0.5=3.0 width (30-21)*0.5=4.5, median at 5.5, whiskers 1.5 and 12.5
ok.append(("C figure coordinates", ((21-15)*0.5, (30-21)*0.5, (26-15)*0.5, (18-15)*0.5, (40-15)*0.5) == (3.0, 4.5, 5.5, 1.5, 12.5)))

# Example D
A = [6,7,7,8,8,8,9,9,10]; B = [3,5,7,8,8,9,9,9,9]
ok.append(("D class A mean 8 symmetric (counts 1 2 3 2 1)", F(sum(A),9) == 8 and [A.count(v) for v in range(6,11)] == [1,2,3,2,1]))
ok.append(("D class A within 2 of mean", all(abs(x-8) <= 2 for x in A)))
ok.append(("D class B mean 67/9 ~ 7.4", F(sum(B),9) == F(67,9) and abs(67/9 - 7.4) < 0.05))
ok.append(("D class B counts 1 1 1 2 4 at 3 5 7 8 9", [B.count(v) for v in (3,5,7,8,9)] == [1,1,1,2,4]))
ok.append(("D class B most values above its mean (skewed left)", sum(1 for x in B if x > 67/9) > len(B)/2))
ok.append(("D class B min 4.4 below mean", abs((67/9 - 3) - 4.44) < 0.01))
ok.append(("D ranges 6 vs 4; B larger sd", max(B)-min(B) == 6 and max(A)-min(A) == 4 and sd(B)[0] > sd(A)[0]))
s, m = sd([2,4,4,7,8])
ok.append(("D mean 5 devs -3 -1 -1 2 3 squares sum 24 /4 = 6", m == 5 and [x-5 for x in [2,4,4,7,8]] == [-3,-1,-1,2,3] and sum((x-5)**2 for x in [2,4,4,7,8]) == 24 and F(24,4) == 6))
ok.append(("D s = sqrt6 ~ 2.4", abs(s - math.sqrt(6)) < 1e-12 and round(s, 1) == 2.4))

# Practice
d = [7, 9, 9, 12, 13, 16]
ok.append(("(a) mean 11 median 10.5 mode 9 range 9", (F(sum(d),6), median(d), multimode(d), max(d)-min(d)) == (11, F(21,2), [9], 9)))
e = [22, 25, 28, 26, 79, 24]
ok.append(("(b) sorted, outlier 79", sorted(e) == [22,24,25,26,28,79]))
ok.append(("(b) with: 34, 25.5, none, 57", (F(sum(e),6), median(e), len(multimode(e)) == 6, max(e)-min(e)) == (34, F(51,2), True, 57)))
e2 = [x for x in e if x != 79]
ok.append(("(b) without: 25, 25, none, 6", (F(sum(e2),5), median(e2), len(multimode(e2)) == 5, max(e2)-min(e2)) == (25, 25, True, 6)))
ok.append(("(b) effects +9 mean, +51 range, +0.5 median", 34-25 == 9 and 57-6 == 51 and F(51,2)-25 == F(1,2)))
j = [140, 142, 145, 141, 190]
ok.append(("(c) mean 151.6 median 142 no mode", (F(sum(j),5), median(j), len(multimode(j)) == 5) == (F(758,5), 142, True) and float(F(758,5)) == 151.6))
ok.append(("(c) mean above four of five", sum(1 for x in j if x < 151.6) == 4))
g = [8, 15, 10, 20, 14, 9, 16, 12, 25, 13, 16, 10]
ok.append(("(d) sorted", sorted(g) == [8,9,10,10,12,13,14,15,16,16,20,25]))
ok.append(("(d) five numbers 8 10 13.5 16 25, IQR 6", quartiles(g) == (8, 10, F(27,2), 16, 25) and 16 - 10 == 6))
# (e): box plots drawn from five-number summaries X=(2,5,8,11,16), Y=(4,6,7,9,20)
X = (2,5,8,11,16); Y = (4,6,7,9,20)
ok.append(("(e)(i) X median greater", X[2] > Y[2]))
ok.append(("(e)(ii) X IQR 6 > Y IQR 3", (X[3]-X[1], Y[3]-Y[1]) == (6, 3)))
ok.append(("(e)(iii) Y range 16 > X range 14", (Y[4]-Y[0], X[4]-X[0]) == (16, 14)))
# (f)
counts = {2:1, 3:1, 4:2, 5:4, 6:7, 7:5}
vals = [v for v, k in counts.items() for _ in range(k)]
ok.append(("(f) 20 values, sum 110, mean 5.5", len(vals) == 20 and sum(vals) == 110 and F(110,20) == F(11,2)))
ok.append(("(f) 12 of 20 above mean -> skewed left (most above mean)", sum(1 for x in vals if x > 5.5) == 12 and 12 > 10))
ok.append(("(f) tail to the left: counts rise toward the right", list(counts.values())[:5] == sorted(list(counts.values())[:5])))
P = [10,12,12,13,13,14,16]; Q = [4,8,12,13,14,17,22]
ok.append(("(g) sums 90, means equal ~12.9, medians 13", sum(P) == sum(Q) == 90 and abs(90/7 - 12.9) < 0.05 and median(P) == median(Q) == 13))
ok.append(("(g) Q larger sd", sd(Q)[0] > sd(P)[0]))
ok.append(("(g) P within ~3 of mean, Q reaches 8-9 away", max(abs(x - 90/7) for x in P) < 3.2 and 8.5 < max(abs(x - 90/7) for x in Q) < 9.5))
s, m = sd([1,3,5,7,9])
ok.append(("(h) mean 5 devs -4 -2 0 2 4 squares sum 40 /4 = 10 s = sqrt10 ~ 3.2", m == 5 and sum((x-5)**2 for x in [1,3,5,7,9]) == 40 and abs(s - math.sqrt(10)) < 1e-12 and round(s,1) == 3.2))

for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
