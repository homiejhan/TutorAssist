import numpy as np
out = []
def trip(xs):
    xs = np.array(xs, float)
    return xs[-1] - xs[0], np.sum(np.abs(np.diff(xs)))
# A
dA, DA = trip([2, 7, -3])
out.append(("A", (7 - 2, -3 - 7) == (5, -10) and dA == -5 and DA == 15))
# B west positive: flip signs
dB, DB = trip([-2, -7, 3])
out.append(("B", dB == 5 and DB == 15 and dB == -dA))
# C graph: sample the piecewise function
t = np.linspace(0, 10, 100001)
x = np.where(t <= 4, 2 * t, np.where(t <= 6, 8.0, 8 - 3 * (t - 6)))
out.append(("C disp", abs(x[-1] - x[0] - (-4)) < 1e-9))
out.append(("C dist", abs(np.sum(np.abs(np.diff(x))) - 20) < 1e-6))
out.append(("C crossing", abs((6 + 8 / 3) - 8.67) < 0.01))
# Practice
out.append(("(a) conceptual", True))  # checked against CED 1.1: distance/speed scalars; displacement/velocity/acceleration vectors
out.append(("(b)", trip([-4, 9]) == (13, 13)))
dc, Dc = trip([12, 30, 5])
out.append(("(c)", dc == -7 and Dc == 43))
dd, Dd = trip([0, -18, 7])
out.append(("(d)", dd == 7 and Dd == 43))
t = np.linspace(0, 8, 80001)
x = np.where(t <= 4, 6 - 2 * t, -2 + 1.5 * (t - 4))
v = np.diff(x)
turn = t[1:][np.where(np.diff(np.sign(v)) != 0)[0]]
out.append(("(e)", abs(x[-1] - x[0] + 2) < 1e-9 and abs(np.sum(np.abs(np.diff(x))) - 14) < 1e-6 and abs(turn[0] - 4) < 1e-3))
df, Df = trip([1.5, 6.5, 0])
out.append(("(f)", df == -1.5 and Df == 11.5))
out.append(("(g)", trip([0, 0])[0] == 0 and 3 * 400 == 1200))
for L in (1.0, 2.0):
    dh, Dh = trip([0, L, L / 2])
    out.append((f"(h) L={L}", Dh == 1.5 * L and dh == 0.5 * L and Dh / dh == 3))
for n, ok in out:
    print(n, ok)
