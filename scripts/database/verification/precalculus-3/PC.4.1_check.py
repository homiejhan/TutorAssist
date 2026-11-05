"""PC.4.1 checks: recompute every example result and answer from the problem statements."""
import math
from fractions import Fraction as F

def period_of(vals, step):
    """smallest shift k (in samples) with vals[i+k]==vals[i] for all i in range"""
    n = len(vals)
    for k in range(1, n):
        if all(vals[i + k] == vals[i] for i in range(n - k)):
            return k * step
    return None

out = []
# Example A: depth d(t) = 6 + 3 sin(pi t/6) is the plotted curve
d = lambda t: 6 + 3 * math.sin(math.pi * t / 6)
ts = [i / 100 for i in range(0, 2401)]
vals = [d(t) for t in ts]
M, m = max(vals), min(vals)
peaks = [t for t in ts if abs(d(t) - M) < 1e-9]
out.append(("A peaks at 3,15", [round(p, 2) for p in peaks] == [3.0, 15.0]))
out.append(("A period 12", abs(d(5.3 + 12) - d(5.3)) < 1e-12))
out.append(("A midline 6 amp 3", round((M + m) / 2, 9) == 6 and round((M - m) / 2, 9) == 3))
out.append(("A d(51)=9", abs(d(51) - 9) < 1e-9))
# increasing intervals: derivative sign
inc = lambda t: math.cos(math.pi * t / 6) > 0
out.append(("A increasing (0,3),(9,15),(21,24)", all(inc(t) for t in [1, 2.9, 9.1, 12, 14.9, 21.1, 23.9]) and not any(inc(t) for t in [3.1, 6, 8.9, 15.1, 18, 20.9])))

# Example B: tank, fill 2 gal/min to 10, drain 10 gal/min to 0
fill_time = F(10, 2); drain_time = F(10, 10); p = fill_time + drain_time
def V(t):
    u = F(t) % p
    return 2 * u if u <= fill_time else 10 - 10 * (u - fill_time)
out.append(("B period 6", p == 6))
out.append(("B midline 5 amp 5", (F(10) + 0) / 2 == 5 and (F(10) - 0) / 2 == 5))
out.append(("B V(40)=8", V(40) == 8))
out.append(("B avg rate over one cycle 0", (V(6) - V(0)) / 6 == 0))
# plotted formula equals V
g = lambda x: 30 - 4 * (x - 6 * math.floor(x / 6)) - abs(6 * (x - 6 * math.floor(x / 6)) - 30)
out.append(("B graph formula matches", all(abs(g(x / 10) - float(V(F(x, 10)))) < 1e-9 for x in range(0, 180))))

# Example C: table
tC = [0, 10, 20, 30, 40, 50, 60, 70, 80]; hC = [2, 9, 16, 9, 2, 9, 16, 9, 2]
pC = period_of(hC, 10)
hf = lambda t: hC[(t % pC) // 10]
out.append(("C period 40", pC == 40))
out.append(("C midline 9 amp 7", (max(hC) + min(hC)) / 2 == 9 and (max(hC) - min(hC)) / 2 == 7))
out.append(("C h(130)=9 h(1000)=2", hf(130) == 9 and hf(1000) == 2))
tops = [t for t in range(0, 181, 10) if hf(t) == 16]
out.append(("C tops", tops == [20, 60, 100, 140, 180]))

# Practice f(x) = 3|x mod 4 - 2| - 1 (the plotted graph)
f = lambda x: 3 * abs(F(x) % 4 - 2) - 1
xs = [F(i, 4) for i in range(0, 49)]
fv = [f(x) for x in xs]
out.append(("(a) period 4", period_of(fv, F(1, 4)) == 4))
out.append(("(a) M5 m-1 midline 2 amp 3", max(fv) == 5 and min(fv) == -1 and (5 - 1) / 2 == 2 and (5 + 1) / 2 == 3))
out.append(("(b) f(37)=2 f(50)=-1 f(-3)=2", f(37) == 2 and f(50) == -1 and f(-3) == 2))
incr = lambda x: f(x + F(1, 100)) > f(x)
out.append(("(c) inc (2,4),(6,8),(10,12)", all(incr(F(a)) for a in [2.1, 3.5, 6.1, 7.9, 10.1, 11.5]) and not any(incr(F(a)) for a in [0.1, 1.9, 4.1, 5.9, 8.1, 9.9])))
avg = lambda a, b: (f(b) - f(a)) / (b - a)
out.append(("(d) -3, 0, 0", avg(0, 2) == -3 and avg(0, 4) == 0 and avg(5, 17) == 0))

# (e) g period 5
gv = {1: 4, 3: -2}
gg = lambda x: gv[x % 5]
out.append(("(e) 4,-2,-2", gg(11) == 4 and gg(-2) == -2 and gg(28) == -2))

# (f) pendulum
tF = [F(i, 2) for i in range(9)]; dF = [30, 22, 14, 22, 30, 22, 14, 22, 30]
pF = period_of(dF, F(1, 2))
df = lambda t: dF[int((F(t) % pF) * 2)]
out.append(("(f) period 2 midline 22 amp 8", pF == 2 and (30 + 14) / 2 == 22 and (30 - 14) / 2 == 8))
out.append(("(f) d(7.5)=22 d(11)=14", df(F(15, 2)) == 22 and df(11) == 14))

# (g) conceptual. (i) period = 1/80 min in seconds
out.append(("(g) 1/80 min = 0.75 s", F(60, 80) == F(3, 4)))
# (ii) distance increasing -> not periodic; (iii) decreasing peaks -> not periodic; (iv) minute hand 60 min
# checked against Blitzer §4.2 definition f(t+p)=f(t) for all t

# (h) Ferris wheel: diameter 50, low 3, 8 min, board at bottom
r = 25; low = 3; P = 8
hW = lambda t: low + r - r * math.cos(2 * math.pi * t / P)
out.append(("(h) M53 m3 mid28 amp25", hW(4) == 53 and abs(hW(0) - 3) < 1e-12 and low + r == 28))
out.append(("(h) h(20)=53 h(26)=28", abs(hW(20) - 53) < 1e-9 and abs(hW(26) - 28) < 1e-9))
# key graph y = 28 - 25cos(pi x/4) is hW
out.append(("(h) graph formula", all(abs(hW(t) - (28 - 25 * math.cos(math.pi * t / 4))) < 1e-9 for t in range(17))))

for name, ok in out:
    print(ok, name)
