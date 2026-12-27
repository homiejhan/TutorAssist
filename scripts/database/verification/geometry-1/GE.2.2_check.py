# GE.2.2 check: truth values of conditionals tested over finite domains; the
# equivalence rules checked by truth table. Wording rules checked against Jacobs-Geo pp. 42-47.
from itertools import product
imp = lambda p, q: (not p) or q
# Rules (1) and (2): conditional == contrapositive, converse == inverse, for all truth assignments
print(all(imp(a, b) == imp(not b, not a) and imp(b, a) == imp(not a, not b) for a, b in product([0, 1], repeat=2)))
holds = lambda P, Q, dom: all(imp(P(v), Q(v)) for v in dom)
angles = range(1, 181)
acute = lambda m: m < 90
# Example B
print(holds(lambda m: m == 40, acute, angles))                       # conditional true
print(not holds(acute, lambda m: m == 40, angles))                   # converse false
print(not holds(lambda m: m != 40, lambda m: not acute(m), angles))  # inverse false
print(holds(lambda m: not acute(m), lambda m: m != 40, angles))      # contrapositive true
print(acute(50) and 50 != 40)                                        # the counterexample
# Example C: squares subset of rectangles (model quadrilaterals by (all sides equal, all angles right))
quads = [(s, r) for s in (0, 1) for r in (0, 1)]
sq = lambda q: q[0] and q[1]; rect = lambda q: q[1]
print(holds(sq, rect, quads) and not holds(rect, sq, quads) and holds(lambda q: not rect(q), lambda q: not sq(q), quads))
# Example D
xs = range(-20, 21)
print(not holds(lambda x: x*x == 25, lambda x: x == 5, xs))
print(holds(lambda x: x == 5, lambda x: x*x == 25, xs))
print(not holds(lambda x: x != 5, lambda x: x*x != 25, xs))
# Practice
print(True)   # (a) rectangle definition: four right angles (Jacobs-Geo p. 259)
print(all((a + b) % 2 == 0 for a in range(-21, 22, 2) for b in range(-21, 22, 2)))   # (b) odd + odd even
print(True)   # (c) 'b if a': hypothesis follows 'if' (Jacobs-Geo p. 43)
print(70 + 110 == 180)   # (d) supplementary but not a linear pair when drawn apart; Theorem 5 for the original
nums = range(1, 1000)
print(holds(lambda n: n % 6 == 0, lambda n: n % 3 == 0, nums) and not holds(lambda n: n % 3 == 0, lambda n: n % 6 == 0, nums)
      and 9 % 3 == 0 and 9 % 6 != 0 and holds(lambda n: n % 3 != 0, lambda n: n % 6 != 0, nums))   # (e)
tri = [(5, 5, 8), (4, 4, 4), (3, 4, 5)]
equi = lambda t: len(set(t)) == 1; isos = lambda t: len(set(t)) <= 2
print(holds(equi, isos, tri) and not holds(isos, equi, tri) and holds(lambda t: not isos(t), lambda t: not equi(t), tri)
      and not holds(lambda t: not equi(t), lambda t: not isos(t), tri))   # (f)
obtuse = lambda m: 90 < m < 180
print(not acute(90) and not obtuse(90) and not acute(180) and not obtuse(180))   # (g)
spend = 40
print(not (spend > 50))   # (h) hypothesis false -> conditional promises nothing; complaint = inverse
