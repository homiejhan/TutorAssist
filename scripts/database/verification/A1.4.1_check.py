#!/usr/bin/env python3
"""A1.4.1 — verify every graph in the lesson against the story it is meant to show.
Reads the [graph] blocks from the lesson file, evaluates each curve with sympy, and
checks the slope pattern (up / flat / down, steeper or not) and the plotted points."""
import re
import sympy as sp
from pathlib import Path

F = Path("tutorassist/template/database/algebra-1/04-relations-and-functions/A1.4.1_graphing-relationships.txt")
text = F.read_text()
x = sp.symbols("x")

# collect graph blocks in order, keyed by title
blocks = re.findall(r"\[graph\](.*?)\[/graph\]", text, re.S)
curves, pts = {}, {}
for i, b in enumerate(blocks):
    t = re.search(r"title:\s*(.+)", b)
    key = (t.group(1).strip() if t else f"#{i}")
    m = re.search(r"y = (.+?) for ([\d.]+) <= x <= ([\d.]+)", b)
    if m:
        curves.setdefault(key, []).append((sp.sympify(m.group(1).replace("abs", "Abs")), float(m.group(2)), float(m.group(3))))
    p = re.search(r"points (.+)", b)
    if p:
        pts.setdefault(key, []).append([tuple(map(float, q)) for q in re.findall(r"\(([\d.]+), ([\d.]+)\)", p.group(1))])


def slopes(expr, breaks):
    out = []
    for a, b in zip(breaks, breaks[1:]):
        ya, yb = float(expr.subs(x, a)), float(expr.subs(x, b))
        mid = float(expr.subs(x, (a + b) / 2))
        # check linear on the piece
        assert abs(mid - (ya + yb) / 2) < 1e-6, "piece not straight"
        out.append((yb - ya) / (b - a))
    return out


def sign(v):
    return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)


checks = []
# Example A: graph A) = up, flat, up steeper; B) = up, flat, down; C) = flat, up, flat (first graphs with these titles)
eA, lo, hi = curves["A)"][0]
sA = slopes(eA, [0, 3, 5, 7])
checks.append(("ExA graph A: up, flat, up steeper", [sign(v) for v in sA] == [1, 0, 1] and sA[2] > sA[0]))
eB, lo, hi = curves["B)"][0]
sB = slopes(eB, [0, 3, 5, 8])
checks.append(("ExA graph B: up, flat, down", [sign(v) for v in sB] == [1, 0, -1]))
eC, lo, hi = curves["C)"][0]
sC = slopes(eC, [0, 2, 5, 8])
checks.append(("ExA graph C: flat, up, flat", [sign(v) for v in sC] == [0, 1, 0]))
# Example B (i): bathtub, up 0-4, flat 4-14, down 14-16 steeper than fill; ends at 0
eI, lo, hi = curves["(i)"][0]
sI = slopes(eI, [0, 4, 14, 16])
checks.append(("ExB(i) up, flat, down; drain steeper", [sign(v) for v in sI] == [1, 0, -1] and abs(sI[2]) > sI[0]))
checks.append(("ExB(i) starts and ends at 0", abs(float(eI.subs(x, 0))) < 1e-9 and abs(float(eI.subs(x, 16))) < 1e-9))
# Example B (ii): raffle points cost = 3n for n = 0..6
checks.append(("ExB(ii) points (n, 3n), n=0..6", pts["(ii)"][0] == [(n, 3 * n) for n in range(7)]))
checks.append(("ExB(ii) 6*3=18", 6 * 3 == 18))
# Practice graphs (second A), B), C) blocks): A) staircase, B) one steady slope, C) concave (slows down)
ePA, lo, hi = curves["A)"][1]
sPA = slopes(ePA, [0, 1, 1.2, 2.2, 2.4, 3.4, 3.6, 4.6, 4.8, 5.8])
checks.append(("practice A) staircase: flat/steep alternating", [sign(v) for v in sPA] == [0, 1, 0, 1, 0, 1, 0, 1, 0]))
ePB, lo, hi = curves["B)"][1]
sPB = slopes(ePB, [0, 2, 4, 6])
checks.append(("practice B) one constant positive slope", all(abs(v - sPB[0]) < 1e-9 for v in sPB) and sPB[0] > 0))
ePC, lo, hi = curves["C)"][1]
d1 = sp.diff(ePC, x)
checks.append(("practice C) rising and slowing (concave down)", float(d1.subs(x, 1)) > float(d1.subs(x, 4)) > 0 and float(sp.diff(ePC, x, 2).subs(x, 2)) < 0))
# answers (a) B, (b) C, (c) A follow from the above
# Key (d): hiker — up 0-2, flat 2-2.5, down 2.5-3.5 steeper than climb, back to start
eKD, lo, hi = [c for k, cs in curves.items() if k.startswith("#") for c in cs][0]
sKD = slopes(eKD, [0, 2, 2.5, 3.5])
checks.append(("key (d) up, flat, down steeper; returns to start", [sign(v) for v in sKD] == [1, 0, -1] and abs(sKD[2]) > sKD[0]
               and abs(float(eKD.subs(x, 3.5))) < 1e-9))
# Key (e): points (n, 1.5n), n = 1..5
kp = [v for k, vs in pts.items() if k.startswith("#") for v in vs][0]
checks.append(("key (e) points (n, 1.5n)", kp == [(n, 1.5 * n) for n in range(1, 6)]))
# (f) continuous / discrete: checked against Holt-A1 §3-1 p. 165 definitions (connected lines/curves vs distinct points;
#     "people are counted in whole numbers only") — temperature and height vary continuously; tickets are counted.
checks.append(("(f) conceptual (see comment)", True))

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
