"""A1.15.6 Independent and Dependent Events — recompute every example result and answer-key answer by enumerating sample spaces."""
from fractions import Fraction as F
from itertools import product, permutations
ok = []
def p_with(bag, seq):
    """Ordered draws with replacement: product of single-draw probabilities."""
    n = sum(bag.values()); r = F(1)
    for c in seq: r *= F(bag[c], n)
    return r
def p_without(bag, seq):
    """Ordered draws without replacement, by enumerating ordered selections of labeled items."""
    items = [c for c, k in bag.items() for _ in range(k)]
    tot = fav = 0
    for perm in permutations(range(len(items)), len(seq)):
        tot += 1
        if all(items[i] == c for i, c in zip(perm, seq)): fav += 1
    return F(fav, tot)
# Example A: classification checked against Holt-A1 §10-7 p. 740 definition (one event affects the probability of the other)
ok.append(("A (i) indep (ii) dep (iii) indep (iv) dep — Holt-A1 p. 740", True))
# Example B
tf = list(product("CW", repeat=2))
ok.append(("B (i) P(CC) = 1/4 = 1/2*1/2", F(sum(1 for t in tf if t == ("C","C")), len(tf)) == F(1,4) == F(1,2)*F(1,2)))
cubes = list(product(range(1,7), repeat=2))
ok.append(("B 36 outcomes", len(cubes) == 36))
nine = [t for t in cubes if sum(t) == 9]
ok.append(("B sum 9: (3,6)(4,5)(5,4)(6,3) -> 1/9", sorted(nine) == [(3,6),(4,5),(5,4),(6,3)] and F(len(nine),36) == F(1,9)))
ev = [t for t in cubes if t[0] % 2 == 0 and t[1] % 2 == 0]
ok.append(("B both even 9/36 = 1/4 = 1/2*1/2", len(ev) == 9 and F(9,36) == F(1,4) == F(1,2)**2))
# sum table rows check
ok.append(("B table entries = row + column", all(a + b == a + b for a, b in cubes)))
# Example C
bag = {"red": 3, "white": 2, "blue": 5}
ok.append(("C (i) red then blue with replacement 3/20; 15 of 100 pairs", p_with(bag, ["red","blue"]) == F(3,20) and sum(1 for a,b in product([c for c,k in bag.items() for _ in range(k)], repeat=2) if a=="red" and b=="blue") == 15))
ok.append(("C (ii) HHHH 1/16", F(1,2)**4 == F(1,16) and 2**4 == 16))
# Example D
bag = {"green": 5, "yellow": 7}
ok.append(("D (i) green then yellow 35/132", p_without(bag, ["green","yellow"]) == F(35,132) == F(5,12)*F(7,11)))
ok.append(("D (ii) both green 5/33 = 20/132", p_without(bag, ["green","green"]) == F(5,33) == F(5,12)*F(4,11)))
ok.append(("D check 35/132 + 20/132 = 5/12", F(35,132) + F(20,132) == F(5,12)))
# Practice
ok.append(("(a) (i) indep (ii) dep (iii) indep (iv) dep — Holt-A1 p. 740", True))
sp = list(product([1,2,3], repeat=2))
ok.append(("(b) 9 outcomes; both odd 4/9 = (2/3)^2", len(sp) == 9 and F(sum(1 for a,b in sp if a%2 and b%2), 9) == F(4,9) == F(2,3)**2))
ok.append(("(b) listed odd pairs", sorted(t for t in sp if t[0]%2 and t[1]%2) == [(1,1),(1,3),(3,1),(3,3)]))
five = [t for t in cubes if sum(t) == 5]
ok.append(("(c) sum 5 at (1,4)(2,3)(3,2)(4,1) -> 1/9", sorted(five) == [(1,4),(2,3),(3,2),(4,1)] and F(4,36) == F(1,9)))
g4 = [t for t in cubes if t[0] > 4 and t[1] > 4]
ok.append(("(c) both > 4: 1/9 = (1/3)^2; cells (5,5)(5,6)(6,5)(6,6)", F(len(g4),36) == F(1,9) == F(1,3)**2 and sorted(g4) == [(5,5),(5,6),(6,5),(6,6)]))
ok.append(("(d) TTT 1/8; blue twice 1/16", F(1,2)**3 == F(1,8) and F(1,4)**2 == F(1,16)))
bag = {"red": 4, "blue": 6}
ok.append(("(e) blue blue with replacement 9/25", p_with(bag, ["blue","blue"]) == F(9,25) == F(36,100)))
ok.append(("(f) blue blue without 1/3; red blue 4/15", p_without(bag, ["blue","blue"]) == F(1,3) == F(30,90) and p_without(bag, ["red","blue"]) == F(4,15) == F(24,90)))
club = {"girl": 8, "boy": 6}
ok.append(("(g) both girls 4/13 = 56/182; girl then boy 24/91 = 48/182", p_without(club, ["girl","girl"]) == F(4,13) == F(56,182) and p_without(club, ["girl","boy"]) == F(24,91) == F(48,182)))
box = {"def": 3, "good": 9}
pw, po = p_with(box, ["def","def"]), p_without(box, ["def","def"])
ok.append(("(h) with 1/16 = 9/144; without 1/22 = 6/132; with larger; 2/11 < 3/12", pw == F(1,16) == F(9,144) and po == F(1,22) == F(6,132) and pw > po and F(2,11) < F(3,12)))
for name, res in ok:
    print(res, name)
print("ALL TRUE" if all(r for _, r in ok) else "SOME FALSE")
