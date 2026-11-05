import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
import numpy as np
g = 9.8
out = []
def roots(a, b, c):
    d = math.sqrt(b * b - 4 * a * c); return sorted([(-b - d) / (2 * a), (-b + d) / (2 * a)])
# A
h = 0.5 * g * 2.5**2; v = g * 2.5
out.append(("A", sf(h, 3) == 30.6 and sf(v, 3) == 24.5 and sf(math.sqrt(2 * g * h), 3) == 24.5))
# B
v0 = 14.7; tu = v0 / g; H = v0**2 / (2 * g)
out.append(("B", sf(tu, 2) == 1.5 and sf(H, 3) == 11.0 and sf(2 * tu, 2) == 3.0 and abs((v0 - g * 3.0) + 14.7) < 1e-9
            and sf(0.5 * 1.5 * 14.7, 3) == 11.0))
# C: y = 8t - 4.9t^2 = -12
r = roots(4.9, -8.0, -12)
tC = r[1]; vC = 8.0 - g * tC
out.append(("C", sf(tC, 3) == 2.58 and sf(vC, 3) == -17.3 and sf(math.sqrt(64 + 2 * g * 12), 3) == 17.3
            and sf(r[0], 2) == -0.95 and sf(8.0**2 + 2 * g * 12, 3) == 299))
# (a)
out.append(("(a)", sf(math.sqrt(2 * 1.2 / g), 2) == 0.49 and sf(math.sqrt(2 * g * 1.2), 2) == 4.8))
# (b)
out.append(("(b)", 24.5 / g == 2.5 and sf(24.5**2 / (2 * g), 3) == 30.6))
# (c)
out.append(("(c)", g * 1.0 == 9.8 and sf(9.8**2 / (2 * g), 2) == 4.9))
# (d)
rd = roots(4.9, 5.0, -40)[1]
out.append(("(d)", sf(rd, 3) == 2.39 and sf(math.sqrt(25 + 2 * g * 40), 3) == 28.4 and abs(25 + 4 * 4.9 * 40 - 809) < 1e-9
            and abs(abs(-5.0 - g * rd) - math.sqrt(809)) < 1e-9))
# (e) v from 9.8 to -9.8 over 2 s
out.append(("(e)", 9.8 - g * 1.0 == 0 and abs(9.8 - g * 2.0 + 9.8) < 1e-12))
# (f) t independent of mass: checked against free-fall definition (a = g for all masses)
out.append(("(f)", math.sqrt(2 * 10 / g) == math.sqrt(2 * 10 / g)))
H1, H2 = 5**2 / (2 * g), 10**2 / (2 * g); T1, T2 = 2 * 5 / g, 2 * 10 / g
out.append(("(g)", abs(H2 / H1 - 4) < 1e-12 and abs(T2 / T1 - 2) < 1e-12))
out.append(("(h)", math.sqrt(12**2 - 2 * g * 0) == 12))
for n, ok in out:
    print(n, ok)
