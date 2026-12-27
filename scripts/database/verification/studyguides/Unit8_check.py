"""Unit 8 (Fluids) study guide: recompute every worked-example result and every Try It
answer from the problem statements, and compare with the values printed in
database/study-guides/physics-1/AP_Physics1_Unit8_Fluids.txt. One True/False per item."""
import math

g = 9.8
P0 = 1.0e5
rho_w, rho_sea = 1000.0, 1025.0
table = {"Air": 1.2, "Fresh water": 1000, "Seawater": 1025, "Ice": 917,
         "Aluminum": 2700, "Iron": 7900, "Mercury": 13600, "Gold": 19300}
results = []


def check(label, stated, computed, rel=0.006, abs_tol=1e-12):
    ok = math.isclose(stated, computed, rel_tol=rel, abs_tol=abs_tol)
    results.append(ok)
    print(f"{ok!s:5}  {label}: stated {stated}, computed {computed:.6g}")


def truth(label, cond):
    results.append(bool(cond))
    print(f"{bool(cond)!s:5}  {label}")


def nearest(rho):
    return min(table, key=lambda k: abs(table[k] - rho))


# ---------------- Section 1 (8.1): picture m-V graph, points (50,40)...(200,160)
pts = [(50, 40), (100, 80), (150, 120), (200, 160)]
check("8.1 graph slope = density (g/cm^3)", 0.80, sum(x * y for x, y in pts) / sum(x * x for x, _ in pts))

# worked example: 10.0 x 4.0 x 5.0 cm, 0.54 kg
V = 10.0 * 4.0 * 5.0
check("WE1 V (cm^3)", 200, V)
rho = 540 / V
check("WE1 rho (g/cm^3)", 2.7, rho)
check("WE1 rho (kg/m^3)", 2700, rho * 1000)
truth("WE1 identified as aluminum", nearest(rho * 1000) == "Aluminum")
check("WE1 SI check", 2700, 0.54 / (V * 1e-6))

# Try It 1
V = math.pi * 1.5 ** 2 * 4.0
check("T1(a) V (cm^3)", 28.3, V)
rho = 223 / V
check("T1(a) rho (g/cm^3)", 7.89, rho)
check("T1(a) rho (kg/m^3)", 7890, rho * 1000)
truth("T1(a) identified as iron", nearest(rho * 1000) == "Iron")
VHg = 223 / 13.6
check("T1(b) V of mercury (cm^3)", 16.4, VHg)
check("T1(b) V of mercury (m^3)", 1.64e-5, VHg * 1e-6)
check("T1(b) check mass (kg)", 0.223, 13600 * 1.64e-5, rel=0.01)
check("T1(b) ~58% of the volume", 0.58, VHg / V, rel=0.01)
r1, r2 = 0.060 / 50 * 1000, 0.060 / 25 * 1000
check("T1(c) density before (kg/m^3)", 1.2, r1)
check("T1(c) density after (kg/m^3)", 2.4, r2)
truth("T1(c) density changed -> compressible, not ideal", abs(r2 - r1) > 1e-9)

# ---------------- Section 2 (8.2) worked example: 12 m in fresh water, window 0.030 m^2
pg = rho_w * g * 12
check("WE2 gauge pressure", 1.18e5, pg)
check("WE2 absolute pressure", 2.18e5, P0 + pg)
check("WE2 ~2.2 atm", 2.2, (P0 + pg) / 1.0e5, rel=0.02)
F = ((P0 + pg) - P0) * 0.030
check("WE2 net force on window", 3.53e3, F)
check("WE2 rule of thumb (10 m of water ~ 1 atm) predicts 1.2 atm at 12 m", 1.2, 12 / 10)
truth("WE2 rule-of-thumb estimate agrees with rho g h within 5%", abs(pg / 1.0e5 - 12 / 10) / (pg / 1.0e5) < 0.05)

# Try It 2
pg = rho_sea * g * 30
check("T2(a) gauge pressure", 3.01e5, pg)
check("T2(a) absolute pressure", 4.01e5, P0 + pg)
ratio = (12 / 1.5) ** 2
check("T2(b) area ratio", 64, ratio)
F2 = 1500 * g
check("T2(b) load", 14700, F2)
F1 = F2 / ratio
check("T2(b) F1", 230, F1)
d1 = 0.050 * ratio
check("T2(b) d1 (m)", 3.2, d1)
check("T2(b) work in", 735, F1 * d1)
check("T2(b) work out", 735, F2 * 0.050)

# ---------------- Section 3 (8.3) worked example: 0.54 kg, V = 2.0e-4 m^3, on a string
Fb = rho_w * 2.0e-4 * g
Fg = 0.54 * g
check("WE3 F_b", 1.96, Fb)
check("WE3 F_g", 5.29, Fg)
check("WE3 F_T", 3.33, Fg - Fb)
check("WE3 ratio F_b/F_g = rho_w/rho_Al", 0.370, Fb / Fg)
check("WE3 rho_w/rho_Al", 0.370, 1000 / 2700)
# FBD arrows (0.3 per N): F_g 1.59, F_T 1.0 (0.4 -> 1.4), F_b 0.59 (0.4 -> 0.99)
check("WE3 FBD F_g arrow", 1.59, 0.3 * Fg, rel=0.01)
check("WE3 FBD F_T arrow", 1.00, 0.3 * (Fg - Fb), rel=0.01)
check("WE3 FBD F_b arrow", 0.59, 0.3 * Fb, rel=0.01)

# Try It 3
m = 700 * 0.10 ** 3
check("T3(a) cube mass", 0.70, m)
Fg = m * g
check("T3(a) F_g", 6.86, Fg)
check("T3(a) F_b = F_g (floating)", 6.86, Fg)
depth = (700 / 1000) * 0.10
check("T3(a) depth of bottom", 0.070, depth)
check("T3(a) check F_b from displaced water", 6.86, rho_w * (0.10 * 0.10 * depth) * g)
Fg = 2.4 * g
Fb = rho_w * 9.0e-4 * g
check("T3(b) F_g", 23.5, Fg)
check("T3(b) F_b", 8.82, Fb)
a = (Fg - Fb) / 2.4
check("T3(b) a", 6.1, a, rel=0.01)
check("T3(b) stone density", 2670, 2.4 / 9.0e-4)
check("T3(b) rho_w/rho_stone", 0.375, 1000 / (2.4 / 9.0e-4))
check("T3(b) a = g(1 - rho_w/rho_stone)", a, g * (1 - 1000 / (2.4 / 9.0e-4)))
truth("T3(b) a < g", a < g)

# ---------------- Section 4 (8.4) Torricelli picture: v0 = 5.94 drawn for h = 2.6 - 0.8 = 1.8
check("8.4 picture jet speed sqrt(2 g h)", 5.94, math.sqrt(2 * g * (2.6 - 0.8)))

# worked example: P1 = 3.0e5, v1 = 1.0, A1 = 4.0 cm^2, rise 5.0 m, A2 = 2.0 cm^2
A1, A2, v1, P1 = 4.0e-4, 2.0e-4, 1.0, 3.0e5
Q = A1 * v1
check("WE4 flow rate (m^3/s)", 4.0e-4, Q)
check("WE4 flow rate (L/s)", 0.40, Q * 1000)
v2 = Q / A2
check("WE4 v2", 2.0, v2)
P2 = P1 + 0.5 * rho_w * (v1 ** 2 - v2 ** 2) - rho_w * g * 5.0
check("WE4 P2", 2.50e5, P2)
check("WE4 P2 exact 249,500", 249500, P2)
check("WE4 total downstairs", 300500, P1 + 0 + 0.5 * rho_w * v1 ** 2)
check("WE4 total upstairs", 300500, P2 + rho_w * g * 5.0 + 0.5 * rho_w * v2 ** 2)
check("WE4 climbing costs 49 kPa", 49000, rho_w * g * 5.0)
check("WE4 speeding up costs 1.5 kPa", 1500, 0.5 * rho_w * (v2 ** 2 - v1 ** 2))

# Try It 4
A1 = math.pi * 0.020 ** 2
check("T4(a) A1", 1.26e-3, A1)
Q = A1 * 1.5
check("T4(a) flow rate (m^3/s)", 1.88e-3, Q)
check("T4(a) flow rate (L/s)", 1.88, Q * 1000)
A2 = math.pi * 0.010 ** 2
v2 = Q / A2
check("T4(a) v2", 6.0, v2)
P2 = 2.0e5 + 0.5 * rho_w * (1.5 ** 2 - v2 ** 2)
check("T4(a) pressure drop", 16875, 2.0e5 - P2)
check("T4(a) P2", 1.83e5, P2)
check("T4(a) total point 1", 201125, 2.0e5 + 0.5 * rho_w * 1.5 ** 2)
check("T4(a) total point 2", 201125, P2 + 0.5 * rho_w * v2 ** 2)
h, y = 2.45, 1.25
v = math.sqrt(2 * g * h)
check("T4(b) v", 6.93, v)
check("T4(b) 2gh", 48.0, 2 * g * h, rel=0.001)
t = math.sqrt(2 * y / g)
check("T4(b) fall time", 0.505, t)
check("T4(b) distance", 3.50, v * t)
check("T4(b) 2 sqrt(hy)", 3.50, 2 * math.sqrt(h * y))
check("T4(b) sqrt(hy)", 1.75, math.sqrt(h * y))

print(f"\n{sum(results)}/{len(results)} True")
