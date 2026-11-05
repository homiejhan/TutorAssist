from fractions import Fraction as F
from math import comb
from itertools import product, combinations

# Key idea marbles
print(F(13,41)+F(17,41) == F(30,41))
# gold box: heart or face
print(13+12-3 == 22)
# Example A: a deck
deck = [(r,s) for r in range(1,14) for s in 'HDSC']
P = lambda ev: F(sum(1 for c in deck if ev(c)), 52)
print(P(lambda c: c[1] in 'HC') == F(1,2), P(lambda c: c[0]==1 or c[1] in 'HD') == F(7,13), 26+2 == 28)
# Example B
sport, band, both, n = 18, 12, 7, 30
print(sport-both == 11, band-both == 5, n-(sport+band-both) == 7, F(sport+band-both, n) == F(23,30), 1-F(23,30) == F(7,30))
# Example C: 3 of 12 tickets, 4 winners
S = list(combinations(range(12),3)); win = set(range(4))
atleast = sum(1 for c in S if win & set(c))
print(len(S) == 220, comb(8,3) == 56, atleast == 164, F(164,220) == F(41,55), round(41/55*100,1) == 74.5)
print(comb(4,1)*comb(8,2) + comb(4,2)*comb(8,1) + comb(4,3) == 164)
# Example D
print(abs((0.6+0.5-0.8) - 0.3) < 1e-9, abs(1-0.8-0.2)<1e-9)

# Practice
print(F(1,6)+F(3,6) == F(2,3), F(sum(1 for d in range(1,7) if d==5 or d%2==0),6) == F(2,3))         # (a)
print(P(lambda c: c[0]==13 or c[1]=='S') == F(4,13))                                                  # (b)
print(abs(0.45+0.30-0.12-0.63)<1e-9, abs(1-0.45-0.55)<1e-9)                                           # (c)
print(abs(0.35+0.40-0.75) < 1e-9)                                                                     # (d) P(C and D)=0
print(22-6 == 16, 15-6 == 9, 40-16-6-9 == 9, F(22+15-6,40) == F(31,40), 1-F(31,40) == F(9,40))        # (e)
dice = list(product(range(1,7),repeat=2))
print(F(sum(1 for a,b in dice if a+b==7 or a==b),36) == F(1,3), not any(a+b==7 and a==b for a,b in dice))  # (f)
S = list(combinations(range(9),2)); green=set(range(3))
print(F(sum(1 for c in S if green & set(c)),36) == F(7,12), 1-F(comb(6,2),36) == F(7,12), comb(3,1)*comb(6,1)+comb(3,2) == 21)  # (g)
print(F(120+90-50,200) == F(4,5), 1-F(4,5) == F(1,5), F(70+40,200) == F(11,20))                      # (h)
