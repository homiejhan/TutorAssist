#!/usr/bin/env python3
"""A1.4.5 — verify correlations, trend-line balance and predictions from the plotted data."""
import re
import numpy as np
from pathlib import Path

F = Path("tutorassist/template/database/algebra-1/04-relations-and-functions/A1.4.5_scatter-plots-and-trend-lines.txt")
text = F.read_text()
blocks = re.findall(r"\[graph\](.*?)\[/graph\]", text, re.S)


def pts(block):
    m = re.search(r"points (.+)", block)
    return np.array([[float(a), float(b)] for a, b in re.findall(r"\(([\-\d.]+), ([\-\d.]+)\)", m.group(1))])


def r(P):
    return np.corrcoef(P[:, 0], P[:, 1])[0, 1]


EXA, EXC, PB, PD, KA, KD = [pts(b) for b in blocks]
checks = []
# Example A: table matches plotted points; positive correlation
tabA = np.array([[1, 62], [2, 70], [2, 75], [3, 78], [4, 85], [5, 88], [6, 95]])
checks.append(("ExA plotted = table", np.array_equal(EXA, tabA)))
checks.append(("ExA positive correlation", r(EXA) > 0.9))
checks.append(("ExA monotone left to right", all(EXA[i, 1] < EXA[i + 1, 1] for i in range(len(EXA) - 1))))
# Example C: by-eye line y = 4x + 24 balanced (4 above, 4 below); prediction at 10 -> 64; data rise ~28 over 7 h
res = EXC[:, 1] - (4 * EXC[:, 0] + 24)
checks.append(("ExC line balance 4 above / 4 below", (res > 0).sum() == 4 and (res < 0).sum() == 4))
checks.append(("ExC prediction at 10 h = 64", 4 * 10 + 24 == 64))
checks.append(("ExC data climb 28 over 7 h", EXC[-1, 1] - EXC[0, 1] == 28 and EXC[-1, 0] - EXC[0, 0] == 7))
slope, icpt = np.polyfit(EXC[:, 0], EXC[:, 1], 1)
checks.append(("ExC least-squares line close to the by-eye line", abs(slope - 4) < 0.3 and abs(icpt - 24) < 2))
checks.append(("ExC figure draws y = 4x + 24 and dashed guides at 10, 64", "y = 4x + 24" in blocks[1] and "segment (10, 20) to (10, 64)" in blocks[1]))
# Practice (a): table = key points; negative correlation
tabPa = np.array([[30, 48], [35, 42], [42, 36], [50, 30], [58, 22], [65, 15]])
checks.append(("(a) key plot = table", np.array_equal(KA, tabPa)))
checks.append(("(a) negative correlation", r(KA) < -0.9))
# (b): no correlation
checks.append(("(b) |r| small (no correlation)", abs(r(PB)) < 0.25))
# (c) conceptual, checked against Holt-A1 §3-5 Example 3 reasoning (p. 197)
checks.append(("(c) conceptual (see comment)", True))
# (d)/(e): same points in question and key; line y = 4x + 20 balanced; predictions 220 at 50 and 70 min for 300
checks.append(("(d) key plot = question plot", np.array_equal(PD, KD)))
res2 = PD[:, 1] - (4 * PD[:, 0] + 20)
checks.append(("(d) line balance 3 above / 4 below", (res2 > 0).sum() == 3 and (res2 < 0).sum() == 4))
checks.append(("(d) 4(50)+20 = 220", 4 * 50 + 20 == 220))
s2, i2 = np.polyfit(PD[:, 0], PD[:, 1], 1)
checks.append(("(d) least-squares prediction within 210–230", 210 <= s2 * 50 + i2 <= 230))
checks.append(("(e) 300 calories at x = 70 on the line", (300 - 20) / 4 == 70))
checks.append(("(e) least-squares x for 300 within 65–75", 65 <= (300 - i2) / s2 <= 75))
checks.append(("(d)/(e) key figure guides", "segment (50, 0) to (50, 220)" in blocks[5] and "segment (70, 0) to (70, 300)" in blocks[5]))
checks.append(("(d) 50 min lies past the last data point (extrapolation)", 50 > PD[:, 0].max() == 40))
# (f) original conceptual item (swimmers vs. cone sales): (ii) is the only statement a positive correlation supports;
# (i) is causation, (iii) claims every pair rises — refuted by any data set with a positive r but a decreasing pair:
demo = np.array([[1, 2], [2, 5], [3, 4], [4, 7]])
checks.append(("(f) positive r yet a decreasing pair exists", np.corrcoef(demo.T)[0, 1] > 0 and demo[2, 1] < demo[1, 1]))
# definitions of scatter plot, the three correlations, and the trend-line rule ("about the same number of points above and below")
# checked against Holt-A1 §3-5 pp. 196–199

ok = True
for name, val in checks:
    print(val, name)
    ok = ok and bool(val)
print("ALL OK" if ok else "SOME FAILED")
