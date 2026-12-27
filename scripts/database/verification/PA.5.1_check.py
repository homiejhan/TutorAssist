"""PA.5.1 Ratios — recompute every example and answer-key value from the problem statements."""
from fractions import Fraction as F
from math import gcd

def simp(a, b):
    g = gcd(a, b); return (a // g, b // g)

# Example A: 12 red, 18 blue
print(simp(12, 18) == (2, 3))
print(simp(12, 12 + 18) == (2, 5))
print(F(2, 5) * 30 == 12)
# Example B: 3 flour : 2 sugar; table columns
table = [(3, 2), (6, 4), (9, 6), (15, 10), (12, 8)]
print(all(F(f, s) == F(3, 2) for f, s in table))
# Example C: 4:3, 35 members
box = F(35, 4 + 3); print(box == 5 and 4 * box == 20 and 3 * box == 15)
# (a) 14 girls, 10 boys
print(simp(14, 10) == (7, 5))
# (b) boys to all
print(simp(10, 24) == (5, 12))
# (c) equivalent to 6:8
cands = {(3, 4): True, (9, 12): True, (12, 14): False, (18, 24): True}
print(all((F(a, b) == F(6, 8)) == v for (a, b), v in cands.items()))
# (d) ratio table 5:2 -> pencils 10, 25 -> erasers 4, 10; erasers 8 -> pencils 20
print(F(10, 4) == F(5, 2) and F(25, 10) == F(5, 2) and F(20, 8) == F(5, 2))
# (e) 2:5, 28 quarts
box = F(28, 7); print(2 * box == 8 and 5 * box == 20)
# (f) cats:dogs 3:4, 24 dogs
print(F(3, 4) * 24 == 18)
# (g) 5:3 wins:losses, 32 games
box = F(32, 8); print(5 * box == 20 and 3 * box == 12 and 5 * box - 3 * box == 8)
# (h) conceptual: 3:5 part-to-part -> apples are 3/(3+5) of the fruit. Checked against Holt-A1 §1-8 definition of ratio
print(F(3, 3 + 5) == F(3, 8))
