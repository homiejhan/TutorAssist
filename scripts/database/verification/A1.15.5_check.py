"""A1.15.5 Experimental and Theoretical Probability — recompute every example result and answer-key answer."""
from fractions import Fraction as F
from itertools import product
ok = []
def odds(a, b):
    g = F(a, b); return (g.numerator, g.denominator)
# Example A
spins = {"red": 9, "blue": 6, "green": 5}; n = sum(spins.values())
ok.append(("A trials 20", n == 20))
ok.append(("A P(blue) 3/10 = 30%", F(spins["blue"], n) == F(3, 10) == F(30, 100)))
ok.append(("A P(not green) 3/4 = 75%", F(n - spins["green"], n) == F(3, 4)))
ok.append(("A P(green) 25%, sums to 100%", F(spins["green"], n) == F(1, 4) and F(3,4) + F(1,4) == 1))
ok.append(("A chargers 490/500 = 98%, predict 2940, 60 defective = 2% = 10/500", F(490, 500) == F(98, 100) and F(98,100)*3000 == 2940 and 3000-2940 == 60 and F(60,3000) == F(10,500)))
# Example B
cube = range(1, 7)
ok.append(("B P(mult of 3) 1/3, complement 2/3, non-multiples 1 2 4 5", F(sum(1 for x in cube if x % 3 == 0), 6) == F(1,3) and 1 - F(1,3) == F(2,3) and [x for x in cube if x % 3] == [1,2,4,5]))
bag = {"red": 4, "blue": 5, "green": 3}; m = sum(bag.values())
ok.append(("B 12 marbles, P(green) 1/4", m == 12 and F(bag["green"], m) == F(1, 4) and F(1,4)*12 == 3))
ok.append(("B P(no rain) 65%", 100 - 35 == 65))
# Example C
ok.append(("C odds for red 1:2, against 2:1", odds(4, 8) == (1, 2) and odds(8, 4) == (2, 1)))
ok.append(("C P(red) 1/3 = 1/(1+2)", F(4, 12) == F(1, 3) == F(1, 1 + 2)))
ok.append(("C odds against 7:3 -> P(win) 3/10", F(3, 7 + 3) == F(3, 10)))
ok.append(("C 60% = 3/5 -> odds 3:2 -> 3/5", F(60, 100) == F(3, 5) and odds(3, 5 - 3) == (3, 2) and F(3, 3 + 2) == F(3,5)))
# Example D
run = [3, 1, 3, 4, 1, 2]
seen = set(); first_full = None
for i, r in enumerate(run, 1):
    seen.add(r)
    if len(seen) == 4 and first_full is None: first_full = i
ok.append(("D run: all four first complete on roll 6; distinct values 1-4", first_full == 6 and seen == {1,2,3,4}))
ok.append(("D Ana 1/3 Ben 2/3 unfair; fix 1/2 each", F(2,6) == F(1,3) and F(4,6) == F(2,3) and F(1,3) != F(2,3) and F(3,6) == F(1,2)))
# Practice (a)
ss = [(c, d) for c in "HT" for d in range(1, 7)]
ok.append(("(a) 12 outcomes", len(ss) == 12))
ok.append(("(a)(i) P(7) = 0 impossible", sum(1 for c, d in ss if d == 7) == 0))
ok.append(("(a)(ii) P(tails) = 1/2", F(sum(1 for c, d in ss if c == "T"), 12) == F(1, 2)))
ok.append(("(a)(iii) P(<6) = 5/6 likely", F(sum(1 for c, d in ss if d < 6), 12) == F(5, 6) and F(5,6) > F(1,2)))
# (b)
sp = {"A": 14, "B": 10, "C": 16}; t = sum(sp.values())
ok.append(("(b) 40 trials; P(C) 2/5; P(not A) 13/20", t == 40 and F(16, 40) == F(2, 5) and F(26, 40) == F(13, 20)))
# (c)
ok.append(("(c) 2/250 = 1/125 = 0.008; predict 80", F(2, 250) == F(1, 125) and float(F(1,125)) == 0.008 and F(1, 125) * 10000 == 80))
# (d)
bag = {"red": 6, "white": 4, "blue": 2}; m = sum(bag.values())
ok.append(("(d) 12 marbles; white 1/3; red or blue 2/3; not red 1/2", m == 12 and F(4,12) == F(1,3) and F(8,12) == F(2,3) and 1 - F(6,12) == F(1,2)))
# (e)
ok.append(("(e) blue 40% = 2/5", 100 - 15 - 45 == 40 and F(40,100) == F(2,5)))
# (f)
ok.append(("(f)(i) >4: 2 ways, 4 fail -> 1:2", sum(1 for x in cube if x > 4) == 2 and odds(2, 4) == (1, 2)))
ok.append(("(f)(ii) aces: 4 vs 48 -> against 12:1", odds(52 - 4, 4) == (12, 1)))
ok.append(("(f)(iii) against 5:2 -> P(win) 2/7", F(2, 5 + 2) == F(2, 7)))
# (g)
ok.append(("(g) 1/5 = 2/10 (two digits); 6/20 = 30% vs 20%", F(1,5) == F(2,10) and F(6,20) == F(3,10) == F(30,100) and F(1,5) == F(20,100)))
# (h)
primes = [x for x in range(1, 9) if x > 1 and all(x % k for k in range(2, x))]
ok.append(("(h) primes 2 3 5 7; P(A) = P(B) = 1/2 fair", primes == [2,3,5,7] and F(len(primes), 8) == F(1,2) and F(8 - len(primes), 8) == F(1,2) and sorted(set(range(1,9)) - set(primes)) == [1,4,6,8]))
for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
