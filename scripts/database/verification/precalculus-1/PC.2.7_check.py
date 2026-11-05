"""PC.2.7 checks: models rebuilt from the data/descriptions; regressions recomputed with numpy least squares."""
from fractions import Fraction as F
import numpy as np
import sympy as sp

t, x = sp.symbols('t x')

def d(seq):
    return [seq[i+1] - seq[i] for i in range(len(seq) - 1)]

def close(a, b, tol=0.01):
    return abs(float(a) - float(b)) < tol

out = []
# Example A: arrow heights
H = [6, 41, 66, 81, 86]
out.append(("A first 35,25,15,5; second -10", d(H) == [35, 25, 15, 5] and d(d(H)) == [-10]*3))
h = -5*t**2 + 40*t + 6
out.append(("A h = -5t^2 + 40t + 6 fits all five points", [h.subs(t, k) for k in range(5)] == H))
land = max(sp.solve(sp.Eq(h, 0), t))
out.append(("A lands at t = (40+sqrt1720)/10 ~ 8.15 s", close(land, 8.147) and sp.simplify(land - (40 + sp.sqrt(1720))/10) == 0))
out.append(("A max height 86 m at t = 4", sp.solve(sp.diff(h, t), t) == [4] and h.subs(t, 4) == 86))
out.append(("A h(10) = -94 (outside domain)", h.subs(t, 10) == -94))
# Example B: stopping distances
s = np.array([20, 30, 40, 50, 60]); dist = np.array([42, 74, 116, 168, 228])
out.append(("B first 32,42,52,60; second 10,10,8", d(list(dist)) == [32, 42, 52, 60] and d(d(list(dist))) == [10, 10, 8]))
q = np.polyfit(s, dist, 2)
out.append(("B QuadReg 0.0471 s^2 + 0.889 s + 5.2", close(q[0], 0.0471, 1e-4) and close(q[1], 0.8886, 1e-3) and close(q[2], 5.2, 1e-6)))
out.append(("B predict 45 mph ~ 140.7 ft; 90 mph ~ 467 ft", close(np.polyval(q, 45), 140.65) and close(np.polyval(q, 90), 467.03)))
lin = np.polyfit(s, dist, 1)
res = dist - np.polyval(lin, s)
out.append(("B linear fit residual pattern +,-,-,-,+", list(np.sign(res)) == [1, -1, -1, -1, 1]))
# Example C: bike rental
def B(tt):
    return 8 if tt <= 2 else 8 + 3*(tt - 2)
out.append(("C B(1.5)=8, B(2)=8, B(4.5)=15.5, B(6)=20", B(1.5) == 8 and B(2) == 8 and B(4.5) == 15.5 and B(6) == 20))

# Practice
out.append(("(b) linear y = 1.5x + 3", [1.5*k + 3 for k in range(5)] == [3.0, 4.5, 6.0, 7.5, 9.0] and d([3.0, 4.5, 6.0, 7.5, 9.0]) == [1.5]*4))
Y = [2, 9, 20, 35, 54]
out.append(("(c) second diff 4 -> a = 2; y = 2x^2 + x - 1", d(d(Y)) == [4]*3 and [2*k**2 + k - 1 for k in range(1, 6)] == Y))
Cd = 3/(10 + x)
out.append(("(d) C(x) = 3/(10+x); C(0)=0.3; 10% at x = 20 L", Cd.subs(x, 0) == sp.Rational(3, 10) and sp.solve(sp.Eq(Cd, sp.Rational(1, 10)), x) == [20]
            and sp.limit(Cd, x, sp.oo) == 0))
xs = np.array([1, 2, 3, 4, 5, 6]); ys = np.array([62, 68, 71, 79, 82, 88])
m = np.polyfit(xs, ys, 1)
out.append(("(e) LinReg y = 5.14x + 57.0, r ~ 0.994", close(m[0], 5.1429, 1e-3) and close(m[1], 57.0, 1e-6) and close(np.corrcoef(xs, ys)[0, 1], 0.9945, 1e-3)))
out.append(("(e) predict 3.5 h -> 75.0; 15 h -> 134.1; hits 100 at ~8.4 h", close(np.polyval(m, 3.5), 75.0) and close(np.polyval(m, 15), 134.14)
            and close((100 - m[1]) / m[0], 8.36)))
def ship(w):
    return 5 if w <= 1 else 5 + 1.5*(w - 1)
out.append(("(f) ship(0.5)=5, ship(7.5)=14.75, ship(20)=33.5", ship(0.5) == 5 and ship(7.5) == 14.75 and ship(20) == 33.5))
out.append(("(g) stopping model at 0 mph gives 5.2 ft (should be 0)", close(np.polyval(q, 0), 5.2, 1e-6)))
tt = np.array([1, 2, 4, 8, 12]); C = 20*tt/(tt**2 + 4)
out.append(("(h) data 4, 5, 4, 2.35, 1.62 from 20t/(t^2+4)", np.allclose(C, [4, 5, 4, 2.35, 1.62], atol=0.01)))
qc = np.polyfit(tt, C, 2)
out.append(("(h) quadratic fit negative after ~16.3 h, -1.39 at t=20", close(max(np.roots(qc)), 16.3, 0.05) and close(np.polyval(qc, 20), -1.39)))
out.append(("(h) rational model -> 0 (asymptote), peak 5 at t = 2", sp.limit(20*t/(t**2 + 4), t, sp.oo) == 0
            and sp.solve(sp.diff(20*t/(t**2 + 4), t), t) == [-2, 2]))

for name, ok in out:
    print(ok, name)
print(close(20*20/(20**2 + 4), 0.990, 1e-3), "(h) rational C(20) = 400/404 ~ 0.99")
print(close(0.0471*1600 + 0.889*40 + 5.2, 116.12, 1e-6) and round(0.0471*1600 + 0.889*40 + 5.2, 1) == 116.1, "B hand check d(40) = 116.12 ~ 116.1")
print(F(3, 10)*10 == 3, "(d) acid 0.3*10 = 3 L")
