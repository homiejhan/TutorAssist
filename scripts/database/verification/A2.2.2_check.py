"""A2.2.2 check — linear programming: vertices from the constraints (brute-force over all
pairwise line intersections that satisfy every constraint), then optimum by the vertex
principle (Foerster-AT §4-11 sliding lines; Blitzer-PC §7.6 corner points)."""
from fractions import Fraction as F
from itertools import combinations
res = []

def vertices(cons):
    """cons: list of (a, b, c, sense) meaning a x + b y (sense) c with sense in '<=','>='."""
    pts = set()
    for (a1, b1, c1, _), (a2, b2, c2, _) in combinations(cons, 2):
        det = a1 * b2 - a2 * b1
        if det == 0:
            continue
        x = F(c1 * b2 - c2 * b1, det); y = F(a1 * c2 - a2 * c1, det)
        if all((a * x + b * y <= c) if s == '<=' else (a * x + b * y >= c) for a, b, c, s in cons):
            pts.add((x, y))
    return pts

def opt(cons, obj, kind):
    V = vertices(cons)
    vals = {p: obj(*p) for p in V}
    best = max(vals.values()) if kind == 'max' else min(vals.values())
    return V, vals, best, {p for p, v in vals.items() if v == best}

NN = [(1, 0, 0, '>='), (0, 1, 0, '>=')]
# Example A
V, vals, best, where = opt(NN + [(1, 1, 6, '<='), (1, 3, 12, '<=')], lambda x, y: 3 * x + 4 * y, 'max')
res.append(("ExA", V == {(0, 0), (6, 0), (3, 3), (0, 4)} and best == 21 and where == {(3, 3)} and vals[(6, 0)] == 18 and vals[(0, 4)] == 16))
# Example B
V, vals, best, where = opt(NN + [(1, 1, 5, '>='), (1, 2, 8, '>=')], lambda x, y: 4 * x + 5 * y, 'min')
res.append(("ExB", V == {(0, 5), (2, 3), (8, 0)} and best == 23 and where == {(2, 3)} and vals[(0, 5)] == 25 and vals[(8, 0)] == 32))
# Example C
V, vals, best, where = opt(NN + [(2, 3, 24, '<='), (1, 1, 10, '<=')], lambda x, y: 5 * x + 6 * y, 'max')
res.append(("ExC", V == {(0, 0), (10, 0), (6, 4), (0, 8)} and best == 54 and where == {(6, 4)} and vals[(10, 0)] == 50 and vals[(0, 8)] == 48))
# Practice
va = {p: 2 * p[0] + 3 * p[1] for p in [(0, 0), (5, 0), (4, 3), (0, 4)]}
res.append(("(a)", max(va.values()) == 17 and va[(4, 3)] == 17 and min(va.values()) == 0 and va[(5, 0)] == 10 and va[(0, 4)] == 12))
consb = NN + [(2, 1, 8, '<='), (1, 1, 5, '<=')]
res.append(("(b)", vertices(consb) == {(0, 0), (4, 0), (3, 2), (0, 5)}))
V, vals, best, where = opt(consb, lambda x, y: 4 * x + 3 * y, 'max')
res.append(("(c)", best == 18 and where == {(3, 2)} and vals[(4, 0)] == 16 and vals[(0, 5)] == 15))
V, vals, best, where = opt(consb, lambda x, y: x + 2 * y, 'max')
res.append(("(d)", best == 10 and where == {(0, 5)} and vals[(4, 0)] == 4 and vals[(3, 2)] == 7))
V, vals, best, where = opt(NN + [(1, 1, 4, '>='), (3, 1, 6, '>=')], lambda x, y: 3 * x + 2 * y, 'min')
res.append(("(e)", V == {(0, 6), (1, 3), (4, 0)} and best == 9 and where == {(1, 3)} and vals[(0, 6)] == 12 and vals[(4, 0)] == 12))
V, vals, best, where = opt(NN + [(1, 1, 100, '<='), (120, 80, 9600, '<=')], lambda x, y: 200 * x + 150 * y, 'max')
res.append(("(f)", V == {(0, 0), (80, 0), (40, 60), (0, 100)} and best == 17000 and where == {(40, 60)} and vals[(80, 0)] == 16000 and vals[(0, 100)] == 15000 and 120 * 40 + 80 * 60 == 9600))
V, vals, best, where = opt(NN + [(3, 2, 12, '>='), (2, 4, 16, '>=')], lambda x, y: 2 * x + 3 * y, 'min')
res.append(("(g)", V == {(0, 6), (2, 3), (8, 0)} and best == 13 and where == {(2, 3)} and vals[(0, 6)] == 18 and vals[(8, 0)] == 16 and 3 * 2 + 2 * 3 == 12 and 2 * 2 + 4 * 3 == 16))
V, vals, best, where = opt(consb, lambda x, y: 2 * x + 2 * y, 'max')
res.append(("(h)", best == 10 and where == {(3, 2), (0, 5)} and vals[(4, 0)] == 8))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
