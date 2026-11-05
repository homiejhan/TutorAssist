"""Unit 7 (Oscillations) study guide: recompute every worked-example result and every
Try It answer from the problem statements, and compare with the values printed in
database/study-guides/physics-1/AP_Physics1_Unit7_Oscillations.txt. One True/False per item."""
import math

g = 9.8
results = []


def check(label, stated, computed, rel=0.006, abs_tol=1e-9):
    ok = math.isclose(stated, computed, rel_tol=rel, abs_tol=abs_tol)
    results.append(ok)
    print(f"{ok!s:5}  {label}: stated {stated}, computed {computed:.6g}")


def truth(label, cond):
    results.append(bool(cond))
    print(f"{bool(cond)!s:5}  {label}")


def sample_peaks(f, t0, t1, n=200001):
    """times of local maxima of f on [t0, t1] (graph-reading problems)."""
    dt = (t1 - t0) / (n - 1)
    ts = [t0 + i * dt for i in range(n)]
    ys = [f(t) for t in ts]
    return [ts[i] for i in range(1, n - 1) if ys[i] > ys[i - 1] and ys[i] >= ys[i + 1]]


# ---------------- Section 1 (7.1) worked example: m = 0.40 kg, k = 50 N/m, pulled +0.12 m
m, k, x0 = 0.40, 50.0, 0.12
A = abs(x0)
check("WE1 amplitude", 0.12, A)
F = -k * x0; a = F / m
check("WE1 F at release", -6.0, F)
check("WE1 a at release", -15, a)
check("WE1 F_g = mg ~ 3.9 N", 3.9, m * g, rel=0.01)
F2 = -k * (-0.050); a2 = F2 / m
check("WE1 F at x=-0.050", 2.5, F2)
check("WE1 a at x=-0.050", 6.25, a2)
check("WE1 a/x = -k/m (release)", -125, a / x0)
check("WE1 a/x = -k/m (x=-0.050)", -125, a2 / -0.050)
# FBD arrows to scale (0.25 per N): F_s 1.5, F_N = F_g 0.98
check("WE1 FBD F_s/F_g arrow ratio", 1.5 / 0.98, abs(F) / (m * g), rel=0.01)

# ---------------- Section 1 Try It: m = 0.60 kg, k = 45 N/m, pulled 0.20 m LEFT
m, k, x0 = 0.60, 45.0, -0.20
check("T1(a) amplitude", 0.20, abs(x0))
F = -k * x0; a = F / m
check("T1(a) F at release (+ = right)", 9.0, F)
check("T1(a) a at release", 15, a)
F_b = -k * 0.080; a_b = F_b / m
check("T1(b) F at x=+0.080", -3.6, F_b)
check("T1(b) a at x=+0.080", -6.0, a_b)
check("T1(b) F_g = mg", 5.88, m * g)
check("T1(b) a/x both parts = -k/m", -k / m, a / x0)
check("T1(b) a/x part (b)", -75, a_b / 0.080)
check("T1(b) FBD arrows 0.9 : 1.47 to scale", 0.9 / 1.47, abs(F_b) / (m * g), rel=0.01)
xs, Fs = [0.030, 0.060, 0.090], [-0.36, -0.72, -1.08]
ratios = [Fi / xi for xi, Fi in zip(xs, Fs)]
truth("T1(c) F/x constant and negative (SHM)", max(ratios) - min(ratios) < 1e-9 and ratios[0] < 0)
check("T1(c) k_eff", 12, -ratios[0])

# ---------------- Section 2 (7.2) worked example: m = 0.50 kg, k = 32 N/m, T = 0.785 s
m, k = 0.50, 32.0
T = 2 * math.pi * math.sqrt(m / k)
check("WE2 T", 0.785, T)
check("WE2 f", 1.27, 1 / T)
check("WE2 m x4", 1.57, 2 * math.pi * math.sqrt(4 * m / k))
check("WE2 k x9", 0.262, 2 * math.pi * math.sqrt(m / (9 * k)))
check("WE2 amplitude doubled (T unchanged)", 0.785, T)
check("WE2 check fT", 1.00, 1.27 * 0.785, rel=0.01)
# lab-skill table: T = 2 pi sqrt(l/g) rounded to 2 decimals; T^2 column; slope; g
ls = [0.20, 0.40, 0.60, 0.80]
Ttab = [0.90, 1.27, 1.55, 1.80]
T2tab = [0.81, 1.61, 2.40, 3.24]
truth("WE2 table T values = 2pi sqrt(l/9.8) to 0.01 s",
      all(abs(2 * math.pi * math.sqrt(l / g) - Tt) <= 0.006 for l, Tt in zip(ls, Ttab)))
truth("WE2 table T^2 = T^2 (to 0.01)", all(abs(Tt ** 2 - T2) <= 0.006 for Tt, T2 in zip(Ttab, T2tab)))
slope = sum(l * y for l, y in zip(ls, T2tab)) / sum(l * l for l in ls)
check("WE2 best-fit slope through origin", 4.03, slope, rel=0.003)
check("WE2 g from slope", 9.8, 4 * math.pi ** 2 / 4.03, rel=0.003)

# ---------------- Section 2 Try It: 0.30 kg, 24 oscillations in 18.0 s
m = 0.30
T = 18.0 / 24
check("T2(a) T", 0.750, T)
check("T2(a) f", 1.33, 1 / T)
k = 4 * math.pi ** 2 * m / T ** 2
check("T2(a) k", 21.1, k)
check("T2(b) T with 1.20 kg", 1.50, 2 * math.pi * math.sqrt(1.20 / k))
check("T2(b) amplitude doubled: T same", 1.50, 2 * math.pi * math.sqrt(1.20 / k))
check("T2(c) pendulum length", 0.140, g * T ** 2 / (4 * math.pi ** 2))

# ---------------- Section 3 (7.3) worked example: graph y = 0.05 sin(pi t), 0..4 s
x = lambda t: 0.05 * math.sin(math.pi * t)
v = lambda t, h=1e-6: (x(t + h) - x(t - h)) / (2 * h)
pk = sample_peaks(x, 0, 4)
check("WE3 first peak at 0.5 s", 0.5, pk[0], rel=1e-3)
check("WE3 next peak at 2.5 s", 2.5, pk[1], rel=1e-3)
check("WE3 A", 0.05, max(x(t / 1000) for t in range(4001)))
T = pk[1] - pk[0]
check("WE3 T", 2.0, T, rel=1e-3)
check("WE3 f", 0.50, 1 / T, rel=1e-3)
truth("WE3 x(t)=0.05 sin(2 pi 0.5 t) matches graph", all(abs(0.05 * math.sin(2 * math.pi * 0.5 * t / 100) - x(t / 100)) < 1e-12 for t in range(401)))
truth("WE3 t=0.5: v = 0 and a < 0 (x=+A)", abs(v(0.5)) < 1e-6 and -x(0.5) < 0)
truth("WE3 t=1.0: x = 0, v < 0, a = 0", abs(x(1.0)) < 1e-12 and v(1.0) < 0)
check("WE3 x(1.25)", -0.035, x(1.25), rel=0.011)
truth("WE3 t=1.25: still moving left", v(1.25) < 0)

# ---------------- Section 3 Try It: graph y = 0.03 cos(2 pi t / 0.8), mass 0.50 kg
x = lambda t: 0.03 * math.cos(2 * math.pi * t / 0.8)
v = lambda t, h=1e-6: (x(t + h) - x(t - h)) / (2 * h)
pk = sample_peaks(x, 0.05, 1.6)
A = max(abs(x(t / 1000)) for t in range(1601))
check("T3(a) A", 0.030, A)
truth("T3(a) graph starts at a peak, x(0) = +A", abs(x(0) - A) < 1e-12)
check("T3(a) T (peak at t=0 to next peak)", 0.80, pk[0] - 0.0, rel=1e-3)
check("T3(a) f", 1.25, 1 / 0.80)
truth("T3(a) x = 0.030 cos(2.5 pi t)", all(abs(0.030 * math.cos(2.5 * math.pi * t / 100) - x(t / 100)) < 1e-12 for t in range(161)))
check("T3(b) x(0.10)", 0.0212, x(0.10))
truth("T3(b) t=0.20: x=0, v<0, a=0", abs(x(0.20)) < 1e-12 and v(0.20) < 0)
truth("T3(b) t=0.40: x<0 (=-A), v=0, a>0", abs(x(0.40) + 0.03) < 1e-12 and abs(v(0.40)) < 1e-6)
k = 4 * math.pi ** 2 * 0.50 / 0.80 ** 2
check("T3(c) k", 30.8, k)
check("T3(c) |a|max = kA/m", 1.85, k * 0.030 / 0.50)
check("T3(c) check kA", 0.925, k * 0.030, rel=0.003)

# ---------------- Section 4 (7.4) worked example: 0.50 kg, k = 200 N/m, A = 0.10 m
m, k, A = 0.50, 200.0, 0.10
E = 0.5 * k * A ** 2
check("WE4 E", 1.0, E)
vmax = math.sqrt(2 * E / m)
check("WE4 vmax", 2.0, vmax)
check("WE4 vmax = A sqrt(k/m)", 2.0, A * math.sqrt(k / m))
U = 0.5 * k * 0.060 ** 2
check("WE4 U at 0.060", 0.36, U)
check("WE4 K at 0.060", 0.64, E - U)
check("WE4 v at 0.060", 1.6, math.sqrt(2 * (E - U) / m))
check("WE4 bar heights (E=4): K", 2.56, 4 * (E - U) / E)
check("WE4 bar heights (E=4): U", 1.44, 4 * U / E)
check("WE4 graph U_s = 100 x^2 coefficient", 100, 0.5 * k)

# ---------------- Section 4 Try It: 0.80 kg, k = 320 N/m, A = 0.050 m
m, k, A = 0.80, 320.0, 0.050
E = 0.5 * k * A ** 2
check("T4(a) E", 0.40, E)
check("T4(a) vmax", 1.0, A * math.sqrt(k / m))
U = 0.5 * k * (-0.040) ** 2
check("T4(b) U at -0.040", 0.256, U)
check("T4(b) K", 0.144, E - U)
check("T4(b) v", 0.60, math.sqrt(2 * (E - U) / m))
check("T4(b) bar K height (E=4)", 1.44, 4 * (E - U) / E)
check("T4(b) bar U height (E=4)", 2.56, 4 * U / E)
E2 = 0.5 * k * (2 * A) ** 2
check("T4(c) E with 2A", 1.6, E2)
check("T4(c) factor on E", 4, E2 / E)
check("T4(c) vmax with 2A", 2.0, 2 * A * math.sqrt(k / m))
check("T4(c) period unchanged", 0.314, 2 * math.pi * math.sqrt(m / k))

print(f"\n{sum(results)}/{len(results)} True")
