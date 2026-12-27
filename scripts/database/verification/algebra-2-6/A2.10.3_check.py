from fractions import Fraction as F
from math import comb, perm, factorial as f
from itertools import permutations, combinations, product

# Key idea: Foerster Example 4 numbers
print(comb(9,5) == 126, comb(6,3)*comb(3,2) == 60)
# Example A: PIANO begins with vowel, ends with consonant
S = list(permutations("PIANO"))
E = [p for p in S if p[0] in "IAO" and p[-1] in "PN"]
print(len(S) == 120, len(E) == 36, F(len(E), len(S)) == F(3,10))
# Example B/C: committee of 4 from 6W 4M
people = ['W']*6 + ['M']*4
S = list(combinations(range(10),4)); n = len(S)
def nw(c): return sum(1 for i in c if people[i]=='W')
print(n == 210, sum(1 for c in S if nw(c)==2) == 90, F(90,210) == F(3,7))
print([sum(1 for c in S if nw(c)==k) for k in range(5)] == [1,24,90,80,15])
print(sum(1 for c in S if nw(c)>=3) == 95, F(95,210) == F(19,42), round(19/42*100,1) == 45.2)
print(sum(1 for c in S if 0 in c) == 84, F(84,210) == F(2,5))   # Maya = index 0
# Example D: 7 in a row, two adjacent
S = list(permutations(range(7)))
E = [p for p in S if abs(p.index(0)-p.index(1)) == 1]
print(len(S) == 5040, len(E) == 1440, F(len(E), len(S)) == F(2,7))
print(F(5,7)*F(2,6) + F(2,7)*F(1,6) == F(2,7))

# Practice
print(F(3,7) == F(sum(1 for ch in "ALGEBRA" if ch in "AEIOU"), 7))                     # (a)
print(F(sum(1 for a,b in product(range(1,7),repeat=2) if a+b==9), 36) == F(1,9))       # (b)
S = list(permutations("FLOWER")); E=[p for p in S if p[0]=='F' and p[-1]=='R']
print(F(len(E),len(S)) == F(1,30), len(E)==24)                                          # (c)
S = list(permutations(range(1,8),4)); E=[p for p in S if p[-1]%2==0]
print(len(S)==840, len(E)==360, F(len(E),len(S)) == F(3,7))                            # (d)
ph = ['D','D'] + ['G']*8
S = list(combinations(range(10),3)); E=[c for c in S if all(ph[i]=='G' for i in c)]
print(len(S)==120, len(E)==56, F(56,120)==F(7,15))                                      # (e)
mb = ['R']*5+['B']*4
S = list(combinations(range(9),3)); E=[c for c in S if sum(mb[i]=='R' for i in c)==2]
print(len(S)==84, len(E)==40, F(40,84)==F(10,21))                                       # (f)
grp = ['T']*6+['S']*8
S = list(combinations(range(14),5)); E=[c for c in S if sum(grp[i]=='S' for i in c)>=4]
print(len(S)==2002, len(E)==476, F(476,2002)==F(34,143), round(34/143*100,1)==23.8)     # (g)
S = list(permutations(range(8))); E=[p for p in S if {p[0],p[-1]}=={0,1}]
print(len(S)==40320, len(E)==1440, F(1440,40320)==F(1,28), F(2,8)*F(1,7)==F(1,28))     # (h)
