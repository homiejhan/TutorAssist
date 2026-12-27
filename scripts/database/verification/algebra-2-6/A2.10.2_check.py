from math import comb, perm, factorial as f
from itertools import combinations

# Key idea: 4P3 = 24, 4C3 = 4
print(perm(4,3) == 24 and comb(4,3) == 4)
# Example A
print(comb(10,4) == 210 and comb(10,6) == 210 and perm(10,4) == 5040)
# Example B
print(perm(12,4) == 11880 and comb(12,4) == 495 and 495*24 == 11880)
# Example C
print(comb(7,3)*comb(5,2) == 350 and comb(12,5) == 792)
# Example D
print(comb(9,2)+comb(9,3) == 120 == comb(10,3) and comb(9,2)*comb(9,3) == 3024)

# Practice
print(comb(7,3) == 35, comb(12,10) == 66, comb(9,0) == 1)                  # (a)
print(perm(6,3) == 120, comb(6,3) == 20, perm(6,3) == comb(6,3)*f(3))      # (b)
print(perm(15,3) == 2730, comb(15,3) == 455)                                # (c)
print(comb(10,6) == 210)                                                    # (d)
print(comb(14,2) == 91)                                                     # (e)
print(comb(8,2)*comb(6,3) == 560)                                           # (f)
# (g) brute force over 12 bulbs with 3 defective
bulbs = ['D']*3 + ['G']*9
cnt = {k:0 for k in range(5)}
for c in combinations(range(12),4):
    cnt[sum(1 for i in c if bulbs[i]=='D')] += 1
print(cnt[1] == 252, cnt[0]+cnt[1] == 378, [cnt[k] for k in range(4)] == [126,252,108,9], sum(cnt.values()) == 495)
print(2*comb(10,2) == 90)                                                   # (h)
