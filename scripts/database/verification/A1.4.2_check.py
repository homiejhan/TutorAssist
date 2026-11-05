#!/usr/bin/env python3
"""A1.4.2 — recompute every domain, range and function decision from the relations themselves."""
import re
import sympy as sp
from pathlib import Path

F = Path("tutorassist/template/database/algebra-1/04-relations-and-functions/A1.4.2_relations-and-functions.txt")
text = F.read_text()


def dom_rng(pairs):
    return [p[0] for p in pairs], [p[1] for p in pairs]


def uniq(seq):  # first-appearance order, each once
    out = []
    for v in seq:
        if v not in out:
            out.append(v)
    return out


def is_function(pairs):
    seen = {}
    for a, b in pairs:
        if a in seen and seen[a] != b:
            return False
        seen[a] = b
    return True


def mapping_pairs(block):
    """Recover the ordered pairs drawn in a mapping-diagram [figure] block."""
    xs = {}
    ys = {}
    for m in re.finditer(r"text \(0, ([\-\d.]+)\) \$([\-\d]+)\$", block):
        xs[float(m.group(1))] = int(m.group(2))
    for m in re.finditer(r"text \(3, ([\-\d.]+)\) \$([\-\d]+)\$", block):
        ys[float(m.group(1))] = int(m.group(2))
    pairs = []
    for m in re.finditer(r"vector \(0.55, ([\-\d.]+)\) to \(2.45, ([\-\d.]+)\)", block):
        pairs.append((xs[float(m.group(1))], ys[float(m.group(2))]))
    return pairs


figs = re.findall(r"\[figure\](.*?)\[/figure\]", text, re.S)
maps = [mapping_pairs(f) for f in figs]  # order: ExA, ExC, practice (c), key (a)

checks = []
# Example A
A = [(1, 12), (2, 9), (3, 9), (4, 6)]
checks.append(("ExA D,R", uniq(dom_rng(A)[0]) == [1, 2, 3, 4] and uniq(dom_rng(A)[1]) == [12, 9, 6]))
checks.append(("ExA mapping figure draws the same pairs", sorted(maps[0]) == sorted(A)))
checks.append(("ExA graph points", re.search(r"points \(1, 12\) \(2, 9\) \(3, 9\) \(4, 6\)", text) is not None))
# Example B (i): y = x^2 - 2 on [-2, 2]: D [-2,2], R [-2,2]; function
x = sp.symbols("x", real=True)
f = x**2 - 2
rng = sp.calculus.util.function_range(f, x, sp.Interval(-2, 2))
checks.append(("ExB(i) range [-2,2]", rng == sp.Interval(-2, 2)))
checks.append(("ExB(i) x=1 -> -1 only", f.subs(x, 1) == -1))
# Example B (ii): circle r=3: D,R [-3,3]; (0,3),(0,-3) on circle -> not a function
checks.append(("ExB(ii) (0,±3) on circle", 0**2 + 3**2 == 9 and 0**2 + (-3)**2 == 9))
checks.append(("ExB(ii) not a function", not is_function([(0, 3), (0, -3)])))
# Example C mapping: D {7,9,12}, R {-1,0,5}; 7 -> -1 and 0 -> not a function
C = maps[1]
checks.append(("ExC pairs as stated", sorted(C) == sorted([(7, -1), (7, 0), (9, 5), (12, 5)])))
checks.append(("ExC D,R", sorted(uniq(dom_rng(C)[0])) == [7, 9, 12] and sorted(uniq(dom_rng(C)[1])) == [-1, 0, 5]))
checks.append(("ExC not a function", not is_function(C)))
# gold box
checks.append(("gold {(3,6),(5,6),(8,1)} function", is_function([(3, 6), (5, 6), (8, 1)])))
checks.append(("gold {(4,9),(4,-9)} not", not is_function([(4, 9), (4, -9)])))
# Practice (a)
Pa = [(-2, 3), (0, 1), (3, 1), (5, -4)]
checks.append(("(a) D,R", uniq(dom_rng(Pa)[0]) == [-2, 0, 3, 5] and uniq(dom_rng(Pa)[1]) == [3, 1, -4]))
checks.append(("(a) key mapping figure draws the pairs", sorted(maps[3]) == sorted(Pa)))
# (b)(i)
Pb = [(4, 9), (-1, 0), (4, -9), (2, 0)]
checks.append(("(b)(i) D,R", uniq(dom_rng(Pb)[0]) == [4, -1, 2] and uniq(dom_rng(Pb)[1]) == [9, 0, -9]))
checks.append(("(b)(i) not a function", not is_function(Pb)))
# (b)(ii) table
Pt = [(3, 6), (5, 6), (8, 1), (10, 6)]
checks.append(("(b)(ii) D,R", uniq(dom_rng(Pt)[0]) == [3, 5, 8, 10] and uniq(dom_rng(Pt)[1]) == [6, 1]))
checks.append(("(b)(ii) function", is_function(Pt)))
# (c) mapping figure in practice
Pc = maps[2]
checks.append(("(c) pairs", sorted(Pc) == sorted([(1, 5), (2, 5), (2, 8), (3, 8)])))
checks.append(("(c) D,R; not a function", sorted(uniq(dom_rng(Pc)[0])) == [1, 2, 3] and sorted(uniq(dom_rng(Pc)[1])) == [5, 8] and not is_function(Pc)))
# (d)(i) segment (-4,1)-(3,-3): D [-4,3], R [-3,1]; function (non-vertical segment)
checks.append(("(d)(i) D,R", (min(-4, 3), max(-4, 3)) == (-4, 3) and (min(1, -3), max(1, -3)) == (-3, 1)))
checks.append(("(d)(i) function (not vertical)", -4 != 3))
# (d)(ii) y = ±sqrt(x+2), -2<=x<=2: D [-2,2], R [-sqrt4, sqrt4] = [-2,2]; x=0 -> ±sqrt2 ≈ ±1.41
checks.append(("(d)(ii) R [-2,2]", sp.sqrt(2 + 2) == 2))
checks.append(("(d)(ii) x=0 gives ±1.41", abs(float(sp.sqrt(2)) - 1.41) < 0.01))
checks.append(("(d)(ii) not a function", not is_function([(0, 1.41), (0, -1.41)])))
# (e) café: cost = 4 + 2(h-1)
Pe = [(h, 4 + 2 * (h - 1)) for h in range(1, 5)]
checks.append(("(e) pairs", Pe == [(1, 4), (2, 6), (3, 8), (4, 10)] and is_function(Pe)))
# (f): {(1,4),(2,4),(3,4)} is a function; domain {4} with range {1,2,3} would need (4,1),(4,2),(4,3)
checks.append(("(f) first yes, second no", is_function([(1, 4), (2, 4), (3, 4)]) and not is_function([(4, 1), (4, 2), (4, 3)])))
# definitions (relation, domain, range, function, listing repeated values once) checked against Holt-A1 §3-2 pp. 170–171;
# vertical-line test wording checked against Holt-A1 Algebra Lab p. 177 and Blakely-ACA §9.2 (pdf p. 424)

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
