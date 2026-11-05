import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
import numpy as np
out = []
# Example A: conceptual — one IV, DV, controls (checked against the definitions in the Vocabulary box)
out.append(("A conceptual", True))
tB = np.array([2.12, 2.18, 2.09, 2.15, 2.21])
mean, half = tB.mean(), (tB.max() - tB.min()) / 2
out.append(("B mean/unc", round(mean, 2) == 2.15 and round(half, 2) == 0.06 and round(100 * half / mean, 1) == 2.8))
v = 1.50 / mean; vmax, vmin = 1.50 / tB.min(), 1.50 / tB.max()
out.append(("B speed", sf(v, 3) == 0.698 and sf(vmax, 3) == 0.718 and sf(vmin, 3) == 0.679 and round((vmax - vmin) / 2, 2) == 0.02))
out.append(("B pct", abs(0.02 / 0.70 - 0.0286) < 0.001))
TC = np.array([1.80, 1.79, 1.81, 1.80, 1.79])
out.append(("C overlap", all(abs(a - b) <= 0.04 for a in TC for b in TC)))
out.append(("C formula", sf(2 * math.pi * math.sqrt(0.80 / 9.8), 3) == 1.80))
# Practice
d = np.array([1.42, 1.38, 1.45, 1.40, 1.35])
out.append(("(b)", round(d.mean(), 2) == 1.40 and round((d.max() - d.min()) / 2, 2) == 0.05 and round(100 * 0.05 / 1.40, 1) == 3.6))
out.append(("(c) conceptual", True))  # checked against the random/systematic definitions
out.append(("gold box", round(0.2 / 20, 3) == 0.01))
out.append(("(d)", round(16.2 / 10, 2) == 1.62 and round(0.2 / 10, 3) == 0.02 and round(0.2 / (0.2 / 10)) == 10 and abs(1.62 - 1.6) <= 0.2))
out.append(("(e) design", True))  # model answer; checked against Key idea steps (1)-(5)
m = np.array([0.10, 0.20, 0.30, 0.40]); x = np.array([0.049, 0.101, 0.148, 0.199])
F = m * 9.8
k0 = np.sum(F * x) / np.sum(x * x)
k1 = np.polyfit(x, F, 1)[0]
out.append(("(f) F row", list(np.round(F, 2)) == [0.98, 1.96, 2.94, 3.92]))
out.append(("(f) k", sf(k0, 3) == 19.7 and sf(k1, 3) == 19.7 and sf(3.92 / 0.199, 3) == 19.7))
lo1, hi1, lo2, hi2 = 1.42 - 0.03, 1.42 + 0.03, 1.44 - 0.03, 1.44 + 0.03
out.append(("mistakes overlap", lo2 < hi1))
lo1, hi1, lo2, hi2 = 2.05 - 0.04, 2.05 + 0.04, 2.08 - 0.04, 2.08 + 0.04
out.append(("(g)", lo2 < hi1 and [round(v, 2) for v in (lo1, hi1, lo2, hi2)] == [2.01, 2.09, 2.04, 2.12] and round(2.08 - 2.05, 2) == 0.03 < 0.04))
g1, g2 = np.array([9.52, 9.55, 9.53]), np.array([9.6, 10.1, 9.7])
out.append(("(h)", (g1.max() - g1.min()) < (g2.max() - g2.min()) and abs(g2.mean() - 9.8) < abs(g1.mean() - 9.8)
            and round(g1.max() - g1.min(), 2) == 0.03 and abs(g2.sum() - 29.4) < 1e-9 and round(g1.mean(), 2) == 9.53))
for n, ok in out:
    print(n, ok)
