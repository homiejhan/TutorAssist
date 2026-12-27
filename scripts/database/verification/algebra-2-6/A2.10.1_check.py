from math import factorial as f, perm
from itertools import permutations

# Example A
print(f(12)//f(9) == 1320, 15*14*13*12 == f(15)//f(11) == 32760)
# Example B
print(perm(11,3) == 990 == 11*10*9)
# Example C: arrangements of PLANET starting with T, ending in vowel
word = "PLANET"
c = sum(1 for p in permutations(word) if p[0]=='T' and p[-1] in 'AE')
print(c == 48)
# Example D: BANANA; 8 around table
print(len(set(permutations("BANANA"))) == 60, f(7) == 5040)

# Practice
print(f(9)//f(6) == 504, f(8)//(f(5)*f(3)) == 56)                      # (a)
print(20*19*18*17 == f(20)//f(16) == 116280)                            # (b)
print(perm(7,2) == 42, perm(6,6) == 720)                                # (c)
print(6*4 == 24, 6+4 == 10)                                             # (d)
print(perm(9,5) == 15120)                                               # (e)
s = sum(1 for p in permutations("STUDY") if p[0] in 'U' and p[-1] in 'STDY')
print(s == 24)                                                          # (f)
print(len(set(permutations("TOMORROW"))) == 3360)                       # (g)
# (h) circular seatings of 6: count distinct up to rotation by brute force
people = "ABCDEF"  # A=Ava, B=Ben
seen = set(); adj = 0
for p in permutations(people):
    # canonical rotation: rotate so 'A' is first
    i = p.index('A'); r = p[i:]+p[:i]
    if r in seen: continue
    seen.add(r)
    if r[1]=='B' or r[-1]=='B': adj += 1
print(len(seen) == 120, adj == 48)                                      # (h)
